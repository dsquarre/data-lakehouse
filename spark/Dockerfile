FROM apache/spark:3.5.10-java17-python3
ARG ICEBERG=1.10.1
ARG NESSIE=0.104.5   # must match the Nessie client bundled in iceberg-spark-runtime
ARG M=https://repo1.maven.org/maven2
USER root
ADD ${M}/org/apache/iceberg/iceberg-spark-runtime-3.5_2.12/${ICEBERG}/iceberg-spark-runtime-3.5_2.12-${ICEBERG}.jar /opt/spark/jars/
ADD ${M}/org/apache/iceberg/iceberg-aws-bundle/${ICEBERG}/iceberg-aws-bundle-${ICEBERG}.jar /opt/spark/jars/
ADD ${M}/org/projectnessie/nessie-integrations/nessie-spark-extensions-3.5_2.12/${NESSIE}/nessie-spark-extensions-3.5_2.12-${NESSIE}.jar /opt/spark/jars/
RUN chmod 644 /opt/spark/jars/*.jar
USER spark
