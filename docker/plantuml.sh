#!/bin/sh
# PlantUML ラッパー (sphinxcontrib-plantuml の既定コマンド "plantuml" として呼ばれる)
# Graphviz (dot) が無いイメージでは、PlantUML 内蔵の Smetana レイアウトエンジンを使う。
set -e
JAVA="/opt/jre/bin/java -Djava.awt.headless=true -Dfile.encoding=UTF-8"
JAR=/opt/plantuml/plantuml.jar
if command -v dot >/dev/null 2>&1; then
  exec $JAVA -jar "$JAR" "$@"
else
  exec $JAVA -jar "$JAR" -Playout=smetana "$@"
fi
