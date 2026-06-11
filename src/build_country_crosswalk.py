from __future__ import annotations

import argparse
import json
import plistlib
import re
import subprocess
import unicodedata
from pathlib import Path

import pandas as pd


DEFAULT_ISO2_TO_ISO3_PLIST = Path(
    "/System/Library/AssetsV2/PreinstalledAssetsV2/RequiredByOs/"
    "com_apple_MobileAsset_GeoPolygonDataAssets/"
    "f07638275578cf09369e0ed9b8c724147aca337f.asset/"
    "AssetData/ISO_Country_Codes_31661_2to3.plist"
)


def clean_country_name(value: object) -> str:
    if pd.isna(value):
        return ""
    text = unicodedata.normalize("NFKC", str(value))
    text = re.sub(r"[\u0591-\u05c7]", "", text)
    text = text.replace("׳", "'").replace("`", "'").replace("´", "'")
    text = text.replace("״", '"').replace("“", '"').replace("”", '"')
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def match_key(value: object) -> str:
    text = clean_country_name(value)
    text = re.sub(r"[\"'.,;:()\\[\\]{}\\-–—]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip().lower()


def load_iso2_to_iso3(path: Path) -> dict[str, str]:
    with path.open("rb") as f:
        data = plistlib.load(f)
    return {str(k).upper(): str(v).upper() for k, v in data.items()}


def load_hebrew_region_names(iso2_codes: list[str]) -> pd.DataFrame:
    script = """
const codes = JSON.parse(process.argv[1]);
const dn = new Intl.DisplayNames(['he'], {type: 'region'});
const out = codes.map(code => ({iso2: code, hebrew_name: dn.of(code)}));
console.log(JSON.stringify(out));
"""
    completed = subprocess.run(
        ["node", "-e", script, json.dumps(iso2_codes)],
        check=True,
        text=True,
        capture_output=True,
    )
    return pd.DataFrame(json.loads(completed.stdout))


def build_crosswalk(
    immigrants_path: Path,
    output_path: Path,
    report_path: Path,
    iso_plist_path: Path = DEFAULT_ISO2_TO_ISO3_PLIST,
) -> pd.DataFrame:
    immigrants = pd.read_csv(
        immigrants_path,
        usecols=["ארץ מוצא"],
        low_memory=False,
    )
    origins = (
        immigrants["ארץ מוצא"]
        .drop_duplicates()
        .rename("origin_country_raw")
        .to_frame()
        .sort_values("origin_country_raw", kind="stable")
        .reset_index(drop=True)
    )
    origins["origin_country_clean"] = origins["origin_country_raw"].map(clean_country_name)
    origins["match_key"] = origins["origin_country_clean"].map(match_key)

    iso2_to_iso3 = load_iso2_to_iso3(iso_plist_path)
    reference = load_hebrew_region_names(sorted(iso2_to_iso3))
    reference["origin_country_iso3"] = reference["iso2"].map(iso2_to_iso3)
    reference["reference_clean"] = reference["hebrew_name"].map(clean_country_name)
    reference["match_key"] = reference["reference_clean"].map(match_key)
    reference = reference.dropna(subset=["origin_country_iso3"])
    reference_unique = reference.drop_duplicates("match_key", keep=False)
    ambiguous_reference_keys = set(
        reference.loc[reference["match_key"].duplicated(keep=False), "match_key"]
    )

    crosswalk = origins.merge(
        reference_unique[["match_key", "origin_country_iso3", "reference_clean", "iso2"]],
        on="match_key",
        how="left",
        validate="many_to_one",
    )
    matched = crosswalk["origin_country_iso3"].notna()
    ambiguous_raw = crosswalk["match_key"].isin(ambiguous_reference_keys)

    crosswalk["matching_method"] = "unmatched_requires_manual_review"
    crosswalk.loc[matched, "matching_method"] = "automatic_exact_match_cldr_hebrew_iso3166"
    crosswalk.loc[ambiguous_raw & ~matched, "matching_method"] = "ambiguous_reference_name"
    crosswalk["match_confidence"] = "none"
    crosswalk.loc[matched, "match_confidence"] = "high"
    crosswalk.loc[ambiguous_raw & ~matched, "match_confidence"] = "low"
    crosswalk["manual_review_required"] = ~matched
    crosswalk["notes"] = ""
    crosswalk.loc[matched, "notes"] = (
        "Matched exact normalized Hebrew country display name from CLDR/Intl.DisplayNames "
        "to macOS ISO-3166 alpha-2/alpha-3 reference."
    )
    crosswalk.loc[~matched, "notes"] = (
        "No exact normalized match to the ISO-3166 Hebrew reference. Requires documented "
        "manual review or an official source-system crosswalk."
    )

    output_cols = [
        "origin_country_raw",
        "origin_country_clean",
        "origin_country_iso3",
        "matching_method",
        "match_confidence",
        "manual_review_required",
        "notes",
    ]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    crosswalk[output_cols].to_csv(output_path, index=False)

    unmatched_values = crosswalk.loc[~matched, "origin_country_raw"].tolist()
    ambiguous_values = crosswalk.loc[ambiguous_raw & ~matched, "origin_country_raw"].tolist()
    report = {
        "unique_origin_countries": int(len(crosswalk)),
        "matched_automatically": int(matched.sum()),
        "manual_review_required": int((~matched).sum()),
        "ambiguous_values": int(len(ambiguous_values)),
        "unmatched_values": int((~matched & ~ambiguous_raw).sum()),
        "unmatched_values_list_json": json.dumps(unmatched_values, ensure_ascii=False),
        "ambiguous_values_list_json": json.dumps(ambiguous_values, ensure_ascii=False),
        "example_matched_values_json": json.dumps(
            crosswalk.loc[matched, ["origin_country_raw", "origin_country_iso3"]]
            .head(10)
            .to_dict("records"),
            ensure_ascii=False,
        ),
        "reference_source": str(iso_plist_path),
        "hebrew_name_source": "Node.js Intl.DisplayNames(['he'], {type: 'region'}), CLDR-backed",
    }
    report_df = pd.DataFrame([report])
    report_df.to_csv(report_path, index=False)

    details_dir = report_path.parent
    unmatched = crosswalk.loc[~matched, ["origin_country_raw", "origin_country_clean", "matching_method"]]
    unmatched.to_csv(details_dir / "country_crosswalk_unmatched_values.csv", index=False)
    examples = pd.concat(
        [
            crosswalk.loc[matched].head(15),
            crosswalk.loc[~matched].head(15),
        ],
        ignore_index=True,
    )
    examples[output_cols].to_csv(details_dir / "country_crosswalk_examples.csv", index=False)
    return crosswalk[output_cols]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--immigrants",
        default="data/processed/immigrants_clean_pre_2023.csv",
    )
    parser.add_argument(
        "--output",
        default="data/mappings/origin_country_to_iso3.csv",
    )
    parser.add_argument(
        "--report",
        default="data/processed/country_crosswalk_validation_report.csv",
    )
    args = parser.parse_args()
    crosswalk = build_crosswalk(Path(args.immigrants), Path(args.output), Path(args.report))
    print(
        json.dumps(
            {
                "rows": len(crosswalk),
                "matched_automatically": int((~crosswalk["manual_review_required"]).sum()),
                "manual_review_required": int(crosswalk["manual_review_required"].sum()),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
