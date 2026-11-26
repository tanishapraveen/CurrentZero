#!/bin/sh
set -eu

runtime=/runtime
binary=/install/usr/local/bin/tesseract
entrypoint=/build/ocr-entrypoint
tessdata=/install/usr/local/share/tessdata
governance="$runtime/usr/share/screenshot-ocr-governance"

mkdir -p \
    "$runtime/usr/local/libexec" \
    "$runtime/usr/local/share/tessdata/configs" \
    "$governance/licenses/tesseract" \
    "$governance/licenses/tessdata-fast" \
    "$governance/licenses/leptonica"

install -m 0755 "$binary" "$runtime/usr/local/libexec/tesseract-engine"
install -m 0755 "$entrypoint" "$runtime/usr/local/libexec/ocr-entrypoint"
install -m 0644 "$tessdata/configs/tsv" \
    "$runtime/usr/local/share/tessdata/configs/tsv"
install -m 0644 /inputs/eng.traineddata \
    "$runtime/usr/local/share/tessdata/eng.traineddata"
install -m 0644 /src/tesseract-5.5.3/LICENSE \
    "$governance/licenses/tesseract/LICENSE"
install -m 0644 /inputs/tessdata-fast-LICENSE \
    "$governance/licenses/tessdata-fast/LICENSE"
install -m 0644 /src/leptonica/leptonica-license.txt \
    "$governance/licenses/leptonica/LICENSE"
install -m 0644 /inputs/provenance.json "$governance/provenance.json"

printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
    component version path sha256 license source \
    > "$governance/runtime-sbom.tsv"

record_file() {
    component=$1
    version=$2
    path=$3
    license=$4
    source=$5
    hash=$(sha256sum "$runtime$path" | awk '{print $1}')
    printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$component" "$version" "$path" "$hash" "$license" "$source" \
        >> "$governance/runtime-sbom.tsv"
}

record_file tesseract 5.5.3 /usr/local/libexec/tesseract-engine Apache-2.0 \
    db0ec62f81b0737fbbe184d8fea40af5738f8eef
record_file ocr-entrypoint 1.0.0 /usr/local/libexec/ocr-entrypoint project-source \
    screenshot-ocr-runtime-1.0.0
record_file tessdata-fast 87416418657359cb625c412a48b6e1d6d41c29bd \
    /usr/local/share/tessdata/eng.traineddata Apache-2.0 \
    tesseract-ocr/tessdata_fast
record_file tesseract-tsv-config 5.5.3 \
    /usr/local/share/tessdata/configs/tsv Apache-2.0 \
    db0ec62f81b0737fbbe184d8fea40af5738f8eef
printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
    leptonica 1.82.0-3 statically-linked \
    155302ee914668c27b6fe3ca9ff2da63b245f6d62f3061c8f27563774b8ae2d6 \
    SEE_PACKAGED_COPYRIGHT 'Debian snapshot 20260803T000000Z' \
    >> "$governance/runtime-sbom.tsv"

{
    ldd "$binary"
    ldd "$entrypoint"
} | awk '$2 == "=>" && $3 ~ /^\// {print $3} $1 ~ /^\// {print $1}' \
    | sort -u > /tmp/runtime-libraries.txt

while IFS= read -r library; do
    [ -n "$library" ] || continue
    destination="$runtime$library"
    mkdir -p "$(dirname "$destination")"
    cp -L "$library" "$destination"

    package=$(dpkg-query -S "$library" 2>/dev/null \
        | head -n 1 | cut -d: -f1 || true)
    if [ -z "$package" ]; then
        real_library=$(readlink -f "$library")
        package=$(dpkg-query -S "$real_library" 2>/dev/null \
            | head -n 1 | cut -d: -f1 || true)
    fi
    [ -n "$package" ] || {
        echo "No Debian package owner for $library" >&2
        exit 1
    }
    version=$(dpkg-query -W -f='${Version}' "$package")
    library_hash=$(sha256sum "$destination" | awk '{print $1}')
    printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$package" "$version" "$library" "$library_hash" \
        SEE_PACKAGED_COPYRIGHT 'Debian snapshot 20260803T000000Z' \
        >> "$governance/runtime-sbom.tsv"

    if [ ! -f "$governance/licenses/$package/copyright" ]; then
        mkdir -p "$governance/licenses/$package"
        install -m 0644 "/usr/share/doc/$package/copyright" \
            "$governance/licenses/$package/copyright"
    fi
done < /tmp/runtime-libraries.txt

dpkg-query -W -f='${binary:Package}\t${Version}\t${source:Package}\n' \
    | sort > "$governance/builder-packages.tsv"

find "$runtime" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +
