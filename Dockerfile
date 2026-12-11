# examples/ のサンプルのビルドと、自動テスト (tests/) の実行に使うイメージ (compose.yaml から使う)。
# 自分のプロジェクトでは pip でインストールして使う想定 (README.md 参照)。
# 依存 (重い層) → ツール本体 (頻繁に変わる層) の順に積み、再ビルドを速くする

# ---- 依存: 軽量版 ----
FROM python:3.12-slim AS base-deps
RUN pip install --no-cache-dir "sphinx>=7.3" "myst-parser>=3"

# ---- PlantUML 用の最小 Java ランタイム (jlink で必要なモジュールだけ) ----
# モジュールは `jdeps --print-module-deps plantuml.jar` の結果
FROM eclipse-temurin:21-jdk AS jre
RUN jlink \
      --add-modules java.base,java.desktop,java.logging,java.prefs,jdk.unsupported \
      --strip-debug --no-header-files --no-man-pages --compress=zip-6 \
      --output /opt/jre

# ---- 依存: rtd_theme / fontawesome / plantuml 入り ----
# Graphviz も入れる場合: docker compose build --build-arg WITH_GRAPHVIZ=true full
FROM base-deps AS full-deps
ARG WITH_GRAPHVIZ=false
ARG PLANTUML_VERSION=1.2026.10
ARG PLANTUML_SHA256=71972b58fe9208a78bbed614c806042b8404ca5f24022581d986bd9a1cc9463e
RUN apt-get update \
 && apt-get install -y --no-install-recommends libfreetype6 fontconfig fonts-ipafont-gothic \
      $( [ "$WITH_GRAPHVIZ" = "true" ] && echo graphviz ) \
 && rm -rf /var/lib/apt/lists/*
COPY --from=jre /opt/jre /opt/jre
ADD --chmod=644 --checksum=sha256:${PLANTUML_SHA256} \
    https://repo1.maven.org/maven2/net/sourceforge/plantuml/plantuml/${PLANTUML_VERSION}/plantuml-${PLANTUML_VERSION}.jar \
    /opt/plantuml/plantuml.jar
COPY --chmod=755 docker/plantuml.sh /usr/local/bin/plantuml
# pillow: sphinxcontrib-plantuml が :scale: / :width: 付きの図の大きさを読むのに使う
RUN pip install --no-cache-dir sphinx-rtd-theme sphinx-fontawesome sphinxcontrib-plantuml pillow

# ---- base: sphinx-onefile + myst-parser ----
FROM base-deps AS base
COPY pyproject.toml README.md LICENSE /tool/
COPY sphinx_onefile /tool/sphinx_onefile
RUN pip install --no-cache-dir /tool
WORKDIR /docs
# 既定: /docs をソースとして /docs/_build/onefile に出力
ENTRYPOINT ["sphinx-build", "-b", "onefile"]
CMD [".", "_build/onefile"]

# ---- full: base + rtd_theme / fontawesome / plantuml ----
FROM full-deps AS full
COPY pyproject.toml README.md LICENSE /tool/
COPY sphinx_onefile /tool/sphinx_onefile
RUN pip install --no-cache-dir /tool
WORKDIR /docs
ENTRYPOINT ["sphinx-build", "-b", "onefile"]
CMD [".", "_build/onefile"]

# ---- test: 自動テスト (tests/) の実行用。ソースはマウントして使うので、コードを変えても再ビルド不要 ----
FROM base-deps AS test
RUN pip install --no-cache-dir pytest defusedxml
ENV PYTHONPATH=/src PYTHONDONTWRITEBYTECODE=1
WORKDIR /src
ENTRYPOINT ["python", "-m", "pytest", "-p", "no:cacheprovider"]
CMD ["tests"]
