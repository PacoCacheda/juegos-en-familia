#!/bin/bash
# Compila las apps en out/: una por juego, el Fotomatón y Juegos en familia.  Uso: bash compilar.sh
set -e
: "${BT:?Indica BT: carpeta build-tools 34}" "${PL:?Indica PL: android.jar de platform-28}" "${R8:?Indica R8: r8.jar}"
[ -f privado/garabatos.jks ] || { mkdir -p privado; keytool -genkeypair -keystore privado/garabatos.jks -storepass android -keypass android -alias p -keyalg RSA -keysize 2048 -validity 3650 -dname CN=Garabatos; }
app() { # nombre, manifiesto, recursos, assets, codigo
  local T=out/apk/$1; rm -rf "$T"; mkdir -p "$T/cl"
  $BT/aapt2 compile --dir "$3" -o "$T/res.zip"
  $BT/aapt2 link -I $PL --manifest "$2" -A "$4" -o "$T/base.apk" "$T/res.zip"
  javac -Xlint:-options -source 8 -target 8 -bootclasspath $PL -d "$T/cl" $(find "$5" -name '*.java')
  java -cp $R8 com.android.tools.r8.D8 --release --min-api 23 --lib $PL --output "$T" $(find "$T/cl" -name '*.class')
  (cd "$T" && zip -q base.apk classes.dex)
  $BT/zipalign -f 4 "$T/base.apk" "$T/al.apk"
  $BT/apksigner sign --ks privado/garabatos.jks --ks-pass pass:android --out "out/$1.apk" "$T/al.apk"
  $BT/apksigner verify --min-sdk-version 23 "out/$1.apk" && echo "firmado $1"
}
for j in garabatos borrones; do app $j juegos/$j/AndroidManifest.xml juegos/$j/res app/assets app/src; done
app juegos_en_familia menu/AndroidManifest.xml menu/res menu/assets menu/src
app fotomaton fotomaton/AndroidManifest.xml fotomaton/res fotomaton/assets fotomaton/src
