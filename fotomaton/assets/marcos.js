// Los marcos, por categorías. «f» y «r» son el fondo y la raya con que la tele enseña la foto.
var MARCOS = {
  'Navidad': [['navidad', 'Guirnalda', '#0A3325', '#E9B949'], ['jersey', 'Jersey feo', '#7E1418', '#FFF4E0'], ['nieve', 'Nieve', '#1E5F87', '#fff'], ['regalo', 'Regalo', '#12583F', '#E9B949'], ['muerdago', 'Muérdago', '#7E2436', '#F9A7AD'], ['reyes', 'Reyes', '#131B40', '#E9B949']],
  'Fin de año': [['ano', 'Año Nuevo', '#2A2A33', '#E0403A'], ['uvas', 'Las uvas', '#32123A', '#8CBF3F'], ['fuegos', 'Fuegos', '#1C2050', '#FFC94A'], ['cotillon', 'Cotillón', '#7A1B49', '#FFC94A'], ['brindis', 'Brindis', '#0A2E31', '#E9B949']],
  'Todo el año': [['fiesta', 'Fiesta', '#3E2A63', '#FFC94A'], ['monstruos', 'Monstruos', '#A8431F', '#FFC94A'], ['periodico', 'Periódico', '#3B372F', '#F3EDDD'], ['busca', 'Se busca', '#4A2A14', '#E6C48F'], ['museo', 'Museo', '#2B2118', '#E9B949'], ['cine', 'Cine', '#303038', '#FFC94A']]
};
function marcoDe(id) { for (var c in MARCOS) for (var k = 0; k < MARCOS[c].length; k++) if (MARCOS[c][k][0] === id) { var m = MARCOS[c][k]; return { id: m[0], n: m[1], f: m[2], r: m[3], c: c }; } return marcoDe('ano'); }
