FROM alpine:3.22 AS download
ARG TARGETARCH
RUN set -eu; \
    case "$TARGETARCH" in \
      amd64) arch=x86_64; sha=86b39675a0677f5a7ff6ed235630bd0f914c47d6181f0c0802f174134e44319e ;; \
      arm64) arch=aarch64; sha=a90f910cfd5830d01a662f1411f3b332aa76370b80071ba61d4e366b87026f15 ;; \
      *) exit 1 ;; \
    esac; \
    wget -qO gnmic.tar.gz "https://github.com/openconfig/gnmic/releases/download/v0.50.0/gnmic_0.50.0_Linux_${arch}.tar.gz"; \
    echo "$sha  gnmic.tar.gz" | sha256sum -c -; \
    tar -xzf gnmic.tar.gz gnmic

FROM alpine:3.22
RUN apk add --no-cache socat
COPY --from=download /gnmic /usr/local/bin/gnmic
WORKDIR /app
COPY --chmod=755 scripts/ ./scripts/
# Encaminhar as consultas locais pela rede de monitorização e manter a shell aberta.
CMD ["sh", "-c", "socat TCP4-LISTEN:57400,bind=127.0.0.1,reuseaddr,fork TCP4:gnmi:57400 & exec sh -i"]
