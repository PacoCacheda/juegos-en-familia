// Listas de palabras. Las de cada casa («Las nuestras») no van aquí: se guardan en la tele.
var PALABRAS = {
  animales: {
    nombre: 'Animales',
    facil: ['perro','gato','pez','pájaro','mariposa','caracol','serpiente','elefante','jirafa','ratón','vaca','cerdito','tortuga','pollito','conejo','oveja','pato','araña','abeja','león'],
    media: ['tiburón','pulpo','canguro','pingüino','cocodrilo','murciélago','erizo','flamenco','medusa','cangrejo','foca','búho','mofeta','avestruz','dinosaurio','caballito de mar','ballena','camaleón','hormiga','gorila'],
    dificil: ['ornitorrinco','perezoso','mantis religiosa','oso hormiguero','pez globo','luciérnaga','perro salchicha','pavo real','mosquito pesado','gato con botas','lobo con piel de cordero','mapache','suricata','gusano de seda','rinoceronte','perro policía']
  },
  comida: {
    nombre: 'Comida',
    facil: ['manzana','plátano','cerezas','zanahoria','pizza','helado','tarta','huevo','queso','pan','piruleta','sandía','fresa','galleta','leche'],
    media: ['paella','croqueta','churros','hamburguesa','palomitas','sushi','tortilla de patatas','jamón','espaguetis','barbacoa','bocadillo','aceituna','aguacate','mazorca de maíz','algodón de azúcar','sopa','huevo frito'],
    dificil: ['gazpacho','cocido','fondue','pan con tomate','la última croqueta','agua con gas','pimiento picante','la receta de la abuela','las sobras','menú del día','chuparse los dedos','dieta','tener hambre','comida quemada','repetir plato']
  },
  cosas: {
    nombre: 'Cosas',
    facil: ['silla','cama','taza','reloj','llave','puerta','libro','gafas','sombrero','zapatilla','paraguas','pelota','globo','corazón','lápiz','tijeras','coche','tren','barco','avión','cohete','bicicleta','autobús','robot'],
    media: ['mochila','semáforo','ascensor','aspiradora','lavadora','maleta','guitarra','piano','tambor','submarino','helicóptero','telescopio','cepillo de dientes','ventilador','linterna','brújula','tobogán','cometa','escalera','mando a distancia'],
    dificil: ['wifi','contraseña','enchufe','cinta adhesiva','código QR','máquina del tiempo','bola de cristal','cargador del móvil','calcetín perdido','imán','grapadora','sacacorchos','mueble sin instrucciones','hucha','aire acondicionado']
  },
  lugares: {
    nombre: 'Lugares',
    facil: ['casa','castillo','playa','parque','colegio','montaña','isla','granja','puente','cine','iglesia','piscina','pirámide'],
    media: ['circo','hospital','aeropuerto','montaña rusa','noria','faro','molino','tienda de campaña','isla desierta','supermercado','biblioteca','estadio de fútbol','zoo','peluquería','torre Eiffel','gasolinera','museo','casa encantada'],
    dificil: ['Egipto','Venecia','el desierto','el Polo Norte','laberinto','Nueva York','la Sagrada Familia','el acueducto de Segovia','la Puerta de Alcalá','sala de espera','atasco','el Camino de Santiago','Japón','Australia','el centro de la Tierra']
  },
  personas: {
    nombre: 'Personajes y oficios',
    facil: ['rey','princesa','payaso','fantasma','bruja','pirata','bebé','policía','cocinero','médica','bombero','vaquero'],
    media: ['astronauta','sirena','dragón','vampiro','espantapájaros','dentista','mago','superhéroe','camarero','futbolista','bailarina','detective','ninja','momia','caballero','cartero','socorrista'],
    dificil: ['árbitro','vecino ruidoso','Cupido','jefe','don Quijote','hombre lobo','turista','espía','hombre invisible','gemelos','cuñado','sonámbulo','Cleopatra','Caperucita Roja','youtuber','reunión infinita']
  },
  acciones: {
    nombre: 'Acciones',
    facil: ['dormir','comer','correr','saltar','llorar','reír','nadar','pintar','cantar','bailar','volar','leer'],
    media: ['montar en bici','lavarse los dientes','pescar','esquiar','hacer la cama','tocar la guitarra','jugar al escondite','tirar un penalti','soplar las velas','hacer una foto','regar las plantas','patinar','pedir un deseo','bostezar','ducharse','estornudar'],
    dificil: ['roncar','quedarse dormido','perder el autobús','llegar tarde','pisar un juguete descalzo','tener cosquillas','teletrabajar','hacer la mudanza','quedarse sin batería','contar ovejas','perder las llaves','buscar aparcamiento','decir una mentira','guardar un secreto','tener hipo','tener una pesadilla','tener vértigo','tener resaca']
  },
  naturaleza: {
    nombre: 'Naturaleza',
    facil: ['sol','luna','estrella','nube','arcoíris','árbol','flor','hoja','lluvia','mar','río','fuego','piedra','seta','cactus'],
    media: ['volcán','tornado','cascada','puesta de sol','tormenta','girasol','palmera','telaraña','ola gigante','iceberg','estrella fugaz','cueva','bosque','huella','nido'],
    dificil: ['eclipse','terremoto','marea baja','otoño','primavera','niebla','gravedad','aurora boreal','eco','Vía Láctea','agujero negro','sombra','viento','calor','trébol de cuatro hojas']
  },
  frases: {
    nombre: 'Frases hechas',
    facil: ['estar en las nubes','dormir como un tronco','llover a cántaros','tener mariposas en el estómago','estar como una cabra','ser una tortuga','tener cara de pez','comer como un pajarito'],
    media: ['dar calabazas','tirar la toalla','ponerse las pilas','tener mala pata','costar un ojo de la cara','tomar el pelo','meter la pata','echar una mano','ahogarse en un vaso de agua','entre la espada y la pared','hacer la pelota'],
    dificil: ['buscar una aguja en un pajar','matar dos pájaros de un tiro','tener la sartén por el mango','irse por las ramas','poner los puntos sobre las íes','fresco como una lechuga','consultar con la almohada','tirar la casa por la ventana','dejar plantado','quedarse en blanco','ver los toros desde la barrera']
  },
  navidad: {
    nombre: 'Navidad',
    facil: ['árbol de Navidad','regalo','estrella','trineo','reno','Papá Noel','campana','vela','calcetín','bola de Navidad','gorro','bufanda','copo de nieve','camello','angelito'],
    media: ['muñeco de nieve','chimenea','villancico','belén','Reyes Magos','turrón','polvorón','roscón de Reyes','zambomba','pandereta','carta a los Reyes','luces de Navidad','saco de regalos','guerra de bolas de nieve','cabalgata','elfo','cordero asado','langostinos','guantes','jersey navideño'],
    dificil: ['amigo invisible','se han acabado las pilas','papel de envolver','lotería de Navidad','el Gordo','cena familiar','regalo que no te gusta','ticket regalo','luces enredadas','aguinaldo','sobremesa','niño de San Ildefonso','compras de última hora','espíritu navideño']
  },
  findeano: {
    nombre: 'Fin de año',
    facil: ['uvas','reloj','copa','globo','confeti','fuegos artificiales','corbata','botella','zapatos de tacón','calendario'],
    media: ['brindis','doce campanadas','Puerta del Sol','cotillón','matasuegras','chocolate con churros','antifaz','bola de discoteca','pajarita','serpentina','vestido de lentejuelas','descorchar una botella','bailar','cuenta atrás'],
    dificil: ['propósito de año nuevo','atragantarse con las uvas','los cuartos','apuntarse al gimnasio','dejar de fumar','ropa interior roja','resaca de año nuevo','concierto de Año Nuevo','volver a casa de madrugada','año bisiesto','primer beso del año','perder la voz']
  }
};
// «Mezcla» junta estas; Navidad y Fin de año se suman aparte cuando toca.
var MEZCLA = ['animales','comida','cosas','lugares','personas','acciones','naturaleza','frases'];
// Para quien aún no lee: la palabra va con su imagen.
var IMAGENES = { 'sol':'☀️','luna':'🌙','estrella':'⭐','nube':'☁️','arcoíris':'🌈','casa':'🏠','árbol':'🌳','flor':'🌷','gato':'🐱','perro':'🐶','pez':'🐟','pájaro':'🐦','mariposa':'🦋','caracol':'🐌','serpiente':'🐍','elefante':'🐘','jirafa':'🦒','ratón':'🐭','vaca':'🐮','cerdito':'🐷','tortuga':'🐢','pollito':'🐥','manzana':'🍎','plátano':'🍌','cerezas':'🍒','zanahoria':'🥕','pizza':'🍕','helado':'🍦','tarta':'🎂','coche':'🚗','autobús':'🚌','tren':'🚂','barco':'⛵','avión':'✈️','cohete':'🚀','bicicleta':'🚲','pelota':'⚽','globo':'🎈','gafas':'👓','sombrero':'🎩','paraguas':'☂️','corazón':'❤️','llave':'🔑','libro':'📖','zapatilla':'👟','fantasma':'👻','robot':'🤖','muñeco de nieve':'⛄','árbol de Navidad':'🎄','regalo':'🎁','Papá Noel':'🎅','campana':'🔔','calcetín':'🧦' };
// No salen con «Apto para niños»: son de adultos o pueden estropear la magia de los regalos.
var SOLO_MAYORES = ['tener resaca','dieta','dejar de fumar','ropa interior roja','resaca de año nuevo','primer beso del año','volver a casa de madrugada','descorchar una botella','ticket regalo','compras de última hora','papel de envolver','regalo que no te gusta'];
if (typeof module !== 'undefined') { module.exports = PALABRAS; module.exports.IMAGENES = IMAGENES; module.exports.SOLO_MAYORES = SOLO_MAYORES; module.exports.MEZCLA = MEZCLA; ['MEZCLA', 'IMAGENES', 'SOLO_MAYORES'].forEach(function (k) { Object.defineProperty(module.exports, k, { enumerable: false }); }); }
