#!/bin/bash
# Crea, si no existen, el certificado del iPad para «¿Qué suena?» en privado/:
#   ca.crt         lo que se instala en el iPad (una vez) para que confíe en la tele
#   servidor.p12   lo que usa la tele para su página segura (https), válido para cualquier 192.168.0.x y 192.168.1.x
# La clave de ca.key no sale nunca de privado/: con ella se podría hacer pasar cualquier web por la tele.
set -e; cd "$(dirname "$0")/.."; mkdir -p privado; cd privado
[ -f ca.key ] || openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 3650 -sha256 -subj "/CN=Juegos en familia (casa)" \
  -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" 2>/dev/null
if [ ! -f servidor.p12 ]; then
  { echo "basicConstraints=CA:FALSE"; echo "keyUsage=critical,digitalSignature,keyEncipherment"; echo "extendedKeyUsage=serverAuth"
    printf "subjectAltName=IP:127.0.0.1"; for r in 0 1; do for i in $(seq 1 254); do printf ",IP:192.168.$r.$i"; done; done; echo; } > ext.cnf
  openssl req -newkey rsa:2048 -nodes -keyout servidor.key -out servidor.csr -subj "/CN=Tele de casa" 2>/dev/null
  openssl x509 -req -in servidor.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out servidor.crt -days 800 -sha256 -extfile ext.cnf 2>/dev/null
  # Cifrado «antiguo» a propósito: Android 9 no abre el moderno.
  openssl pkcs12 -export -legacy -in servidor.crt -inkey servidor.key -certfile ca.crt -name tele -out servidor.p12 -passout pass:musica 2>/dev/null \
   || openssl pkcs12 -export -keypbe PBE-SHA1-3DES -certpbe PBE-SHA1-3DES -macalg sha1 -in servidor.crt -inkey servidor.key -certfile ca.crt -name tele -out servidor.p12 -passout pass:musica
  rm -f servidor.csr ext.cnf ca.srl
fi
echo "certificado listo"
