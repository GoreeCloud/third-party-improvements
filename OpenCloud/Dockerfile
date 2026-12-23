# A minimal Alpine with only what the server needs. It runs as user 1001.
FROM alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf
ARG VERSION
ARG REVISION
RUN apk add --no-cache attr ca-certificates curl mailcap tree && \
    apk upgrade --no-cache && \
    echo 'hosts: files dns' > /etc/nsswitch.conf
LABEL maintainer="OpenCloud GmbH <devops@opencloud.eu>" \
      org.opencontainers.image.title="OpenCloud" \
      org.opencontainers.image.vendor="OpenCloud GmbH" \
      org.opencontainers.image.authors="OpenCloud GmbH" \
      org.opencontainers.image.description="OpenCloud is a modern file-sync and share platform" \
      org.opencontainers.image.licenses="Apache-2.0" \
      org.opencontainers.image.documentation="https://github.com/opencloud-eu/opencloud" \
      org.opencontainers.image.source="https://github.com/opencloud-eu/opencloud" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.revision="${REVISION}"
RUN mkdir -p /var/lib/opencloud /etc/opencloud && chown 1001:1001 /var/lib/opencloud /etc/opencloud
WORKDIR /var/lib/opencloud
COPY --chmod=0755 opencloud /usr/bin/opencloud
USER 1001:1001
EXPOSE 9200/tcp
ENTRYPOINT ["/usr/bin/opencloud"]
CMD ["server"]
