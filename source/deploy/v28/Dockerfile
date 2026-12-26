# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# The omni-v28 governor image: the C++ governor (omni_wire), its Python twin, the Prometheus reader and kubectl.
# Standard-library Python only: nothing is installed with pip. Built from the source folder:
#   docker build -f deploy/v28/Dockerfile --build-arg KUBECTL_VERSION=v1.37.4 -t REGISTRY/omni-v28:TAG .
# Set KUBECTL_VERSION to the cluster's own minor version. The pod runs it as user 65532 with a read-only root file
# system (tools/install_v28.py). tools/install_v28_test.py assembles the same tree from the COPY lines below, builds
# omni_wire in it and runs the entrypoint from it, so a file missing here fails that test.
ARG KUBECTL_VERSION=v1.37.4
FROM registry.k8s.io/kubectl:${KUBECTL_VERSION} AS kubectl
FROM debian:bookworm-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends g++ cmake make && rm -rf /var/lib/apt/lists/*
COPY cpp/agent /src/cpp/agent
COPY cpp/v28 /src/cpp/v28
RUN cmake -S /src/cpp/v28 -B /build -DCMAKE_BUILD_TYPE=Release && cmake --build /build --target omni_wire omni_discover -j4
FROM python:3.12-slim
COPY --from=kubectl /bin/kubectl /usr/local/bin/kubectl
COPY --from=build /build/omni_wire /opt/omni/bin/omni_wire
# the governor's self-wiring (--managers auto) runs omni_discover from beside it
COPY --from=build /build/omni_discover /opt/omni/bin/omni_discover
COPY omnicompass /opt/omni/omnicompass
COPY omni_v28 /opt/omni/omni_v28
COPY v28 /opt/omni/v28
COPY tools/govern_v28.py tools/wire_v28.py tools/feed_prom_v28.py tools/omni_switch.py tools/discover_v28.py /opt/omni/tools/
COPY deploy/v28/entrypoint.sh /opt/omni/deploy/v28/entrypoint.sh
COPY LICENSE NOTICE DISCLOSURES.md /opt/omni/
# whose image this is and on what terms, in the labels every registry, scanner and inventory reads (OCI image spec)
LABEL org.opencontainers.image.title="Omni-Compass omni-v28 governor" \
      org.opencontainers.image.description="The omni-v28 supervisory governor on top of a cluster's own managers. Evaluation and Simulation use only; any commercial use requires a signed, paid Omni-Compass Enterprise License." \
      org.opencontainers.image.vendor="Dubra Software Inc. / The Omni-Compass LLC" \
      org.opencontainers.image.authors="Dubra Software Inc. / The Omni-Compass LLC" \
      org.opencontainers.image.licenses="LicenseRef-OmniCompass-Evaluation-1.0" \
      org.opencontainers.image.url="https://www.omni-compass.com" \
      org.opencontainers.image.source="https://github.com/The-Omni-Compass-LLC/Omni-Compass" \
      org.opencontainers.image.version="omni-v28" \
      com.omni-compass.rights="All rights reserved. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com" \
      com.omni-compass.notice-files="/opt/omni/LICENSE /opt/omni/NOTICE /opt/omni/DISCLOSURES.md"
USER 65532:65532
WORKDIR /opt/omni
