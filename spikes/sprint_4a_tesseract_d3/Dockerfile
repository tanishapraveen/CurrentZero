# syntax=docker/dockerfile:1.7@sha256:a57df69d0ea827fb7266491f2813635de6f17269be881f696fbfdf2d83dda33e

ARG DEBIAN_IMAGE=docker.io/library/debian@sha256:abd67ffcfa541b485a3dff59865ab629aa048a6c613e639d36e7456b0b229241

FROM ${DEBIAN_IMAGE} AS builder

ARG SOURCE_DATE_EPOCH=1784935622
ENV LC_ALL=C.UTF-8 \
    SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH} \
    TZ=UTC

COPY debian.sources /etc/apt/sources.list.d/debian.sources

RUN apt-get -o Acquire::Check-Valid-Until=false update \
    && apt-get install --yes --no-install-recommends \
        build-essential=12.9 \
        cmake=3.25.1-1 \
        libleptonica-dev=1.82.0-3+b3 \
        ninja-build=1.11.1-2~deb12u1 \
        pkg-config=1.8.1-1 \
        time=1.9-0.2 \
    && rm -rf /var/lib/apt/lists/*

COPY inputs/tesseract-5.5.3.tar.gz /inputs/tesseract-5.5.3.tar.gz
COPY inputs/eng.traineddata /inputs/eng.traineddata
COPY inputs/tessdata-fast-LICENSE /inputs/tessdata-fast-LICENSE
COPY assemble_runtime.sh /usr/local/sbin/assemble-runtime
COPY provenance.json /inputs/provenance.json

RUN printf '%s  %s\n' \
        '9218e62793116d42a9f6d14cd9348518b27f382096eea3d0f2d1a24616bb5884' \
        '/inputs/tesseract-5.5.3.tar.gz' \
        | sha256sum --check --strict - \
    && printf '%s  %s\n' \
        '7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2' \
        '/inputs/eng.traineddata' \
        | sha256sum --check --strict - \
    && printf '%s  %s\n' \
        'cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30' \
        '/inputs/tessdata-fast-LICENSE' \
        | sha256sum --check --strict - \
    && mkdir -p /src /build /install /runtime \
    && cmake -E chdir /src cmake -E tar xzf \
        /inputs/tesseract-5.5.3.tar.gz

RUN cmake -S /src/tesseract-5.5.3 -B /build -G Ninja \
        -DCMAKE_BUILD_TYPE=Release \
        -DCMAKE_INSTALL_PREFIX=/usr/local \
        -DCMAKE_C_FLAGS_RELEASE='-O2 -DNDEBUG -ffile-prefix-map=/src/tesseract-5.5.3=/usr/src/tesseract -ffile-prefix-map=/build=/usr/src/tesseract-build' \
        -DCMAKE_CXX_FLAGS_RELEASE='-O2 -DNDEBUG -ffile-prefix-map=/src/tesseract-5.5.3=/usr/src/tesseract -ffile-prefix-map=/build=/usr/src/tesseract-build' \
        -DCMAKE_EXE_LINKER_FLAGS='-Wl,--build-id=none' \
        -DBUILD_SHARED_LIBS=OFF \
        -DBUILD_TESTS=OFF \
        -DBUILD_TRAINING_TOOLS=OFF \
        -DDISABLE_ARCHIVE=ON \
        -DDISABLE_CURL=ON \
        -DENABLE_CCACHE=OFF \
        -DENABLE_NATIVE=OFF \
        -DENABLE_PRECOMPILED_HEADERS=OFF \
        -DGRAPHICS_DISABLED=ON \
        -DOPENMP_BUILD=OFF \
    && cmake --build /build --parallel 2 \
    && DESTDIR=/install cmake --install /build --strip \
    && sh /usr/local/sbin/assemble-runtime

FROM scratch AS runtime

LABEL org.opencontainers.image.title="QuishGuard governed Tesseract D3 candidate" \
      org.opencontainers.image.version="5.5.3" \
      org.opencontainers.image.revision="db0ec62f81b0737fbbe184d8fea40af5738f8eef" \
      org.opencontainers.image.licenses="Apache-2.0" \
      dev.quishguard.classification="research-feasibility-only"

COPY --from=builder /runtime/ /

ENV TESSDATA_PREFIX=/usr/local/share/tessdata \
    LC_ALL=C.UTF-8
USER 65532:65532
ENTRYPOINT ["/usr/local/bin/tesseract"]

FROM runtime AS probe
COPY --from=builder /usr/bin/time /usr/bin/time
ENTRYPOINT ["/usr/bin/time", "-v", "/usr/local/bin/tesseract"]
