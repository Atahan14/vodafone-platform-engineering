FROM eclipse-temurin:17-jre-jammy@sha256:fd8fcfc0a08450cb9989b780d5c2d4e62d10d94bb7a0624e41d5431dc09fbaf9

COPY apache-jmeter-5.6.3.tgz* /tmp/

RUN cd /tmp && \
    sha512sum -c apache-jmeter-5.6.3.tgz.sha512 && \
    mkdir -p /opt/jmeter && \
    tar -xzf apache-jmeter-5.6.3.tgz \
    -C /opt/jmeter --strip-components=1 && \
    rm -f apache-jmeter-5.6.3.tgz*

ENV PATH="/opt/jmeter/bin:${PATH}"
ENV HEAP="-Xms128m -Xmx256m"

WORKDIR /tmp
USER 1000750000:0

ENTRYPOINT ["/opt/jmeter/bin/jmeter"]
