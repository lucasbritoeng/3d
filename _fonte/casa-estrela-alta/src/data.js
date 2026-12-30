import R from '../../rooms.json'; import N from '../../nav.json'; import P from '../../views.json';
export const rooms = R.rooms, doors = R.doors, nav = N;
const r = id => rooms.find(x => x.id === id), z1 = 3.15;
const pt = (id, t, f, room, look, links, x = {}) => ({ id, t, f, room: room && r(room), p: P[id].p, look, links, ...x });
// look: ponto olhado ao chegar; links: [destino, x, y, z do piso no vão]
export const spots = [
  pt('frente', 'Fachada', 'e', null, [5.6, 6, 3.4], [['garagem', 7.6, 2.6, 0]]),
  pt('garagem', 'Garagem', 'e', '13', [6, 8, 1.4], [['frente', 7.6, 1.2, -.15], ['sala', 4.83, 8, 0]]),
  pt('piscina', 'Piscina e deck', 'e', null, [3, 21.2, 1.0], [['gourmet', 4.6, 18.9, 0], ['lavanderia', 11.2, 20.5, 0], ['banhop', 8.12, 20.5, 0]]),
  pt('varanda', 'Varanda da suíte 2', 'e', null, [11, 2.6, 4.6], [['suite2', 6, 3.9, z1]]),
  pt('varandaf', 'Varanda da suíte 4', 'e', null, [3.2, 24, 2.6], [['suite4', 3.2, 18.9, z1]]),
  pt('sala', 'Sala de estar', 0, '1', [3.1, 9.6, 1.0], [['gourmet', 3.9, 13.7, 0], ['suite1', 5.62, 12.95, 0], ['lavabo', 5.62, 9.85, 0], ['garagem', 4.83, 8.3, 0], ['intima', 2.1, 8.2, 0, 'Subir']]),
  pt('gourmet', 'Cozinha gourmet', 0, '3', [4.2, 15.6, 1.1], [['sala', 3.6, 13.6, 0], ['cozinha', 6.85, 14.1, 0], ['piscina', 3.4, 19, 0]]),
  pt('cozinha', 'Cozinha', 0, '2', [7.9, 15.6, 1.2], [['gourmet', 6.95, 14.1, 0], ['lavanderia', 8.95, 16.7, 0]]),
  pt('lavanderia', 'Lavanderia', 0, '10', [8.6, 17.9, 1.1], [['cozinha', 8.95, 16.8, 0], ['piscina', 11.2, 20.5, 0]]),
  pt('suite1', 'Suíte 1', 0, '7', [9.6, 11.1, .8], [['sala', 5.7, 12.95, 0], ['banho1', 7.78, 9.9, 0]]),
  pt('banho1', 'Banho da suíte 1', 0, '8', [9.8, 9, 1.2], [['suite1', 7.78, 9.8, 0]]),
  pt('lavabo', 'Lavabo', 0, '9', [6.4, 8.4, 1.1], [['sala', 5.7, 9.85, 0]]),
  pt('banhop', 'Banho da piscina', 0, '11', [9.6, 19.7, 1.2], [['piscina', 8.12, 20.4, 0]]),
  pt('intima', 'Sala íntima', 1, '23', [3.2, 13, 4.2], [['sala', 3.3, 8.2, z1, 'Descer'], ['suite2', 4.58, 8.2, z1], ['suite3', 5.62, 12.6, z1], ['suite4', 5.03, 13.5, z1]]),
  pt('suite2', 'Suíte 2', 1, '14', [4.9, 6, 3.9], [['intima', 4.58, 8.1, z1], ['varanda', 6, 3.95, z1], ['closet2', 8.05, 4.95, z1]]),
  pt('closet2', 'Closet da suíte 2', 1, '20', [11, 4.8, 4.4], [['suite2', 8.15, 4.95, z1], ['banho2', 8.58, 6.45, z1]]),
  pt('banho2', 'Banho da suíte 2', 1, '17', [11, 7.4, 4.4], [['closet2', 8.58, 6.6, z1]]),
  pt('suite3', 'Suíte 3', 1, '15', [8.4, 15.6, 3.9], [['intima', 5.7, 12.6, z1], ['closet3', 9.83, 12.85, z1]]),
  pt('closet3', 'Closet da suíte 3', 1, '21', [7.6, 11.4, 4.4], [['suite3', 9.83, 12.7, z1], ['banho3', 8.53, 10.4, z1]]),
  pt('banho3', 'Banho da suíte 3', 1, '18', [9.8, 9, 4.4], [['closet3', 8.53, 10.3, z1]]),
  pt('suite4', 'Suíte 4', 1, '16', [2, 16.6, 3.9], [['intima', 5.03, 13.65, z1], ['closet4', 5.62, 17.9, z1], ['varandaf', 3.2, 18.85, z1]]),
  pt('closet4', 'Closet da suíte 4', 1, '22', [7, 17.6, 4.3], [['suite4', 5.75, 17.9, z1], ['banho4', 9.27, 18.5, z1]]),
  pt('banho4', 'Banho da suíte 4', 1, '19', [11.6, 20, 4.2], [['closet4', 9.35, 18.5, z1]]),
];
export const spot = id => spots.find(s => s.id === id);
export const tourOrder = ['frente', 'garagem', 'sala', 'gourmet', 'cozinha', 'lavanderia', 'piscina', 'suite1', 'intima', 'suite2', 'varanda', 'closet2', 'suite3', 'suite4', 'varandaf', 'closet4', 'banho4'];
export const lot = [[0, 0], [11.6, 0], [13.215, 25], [-1.615, 25]];
export const levels = [['Rua', -.40], ['Garagem', -.03], ['Piso do térreo', 0], ['Forro do térreo', 2.70], ['Piso do 1º andar', 3.15], ['Forro do 1º andar', 5.85], ['Respaldo', 6.30], ['Platibanda', 7.00], ['Topo da caixa d\'água', 9.70]];
export const DESC = { J1: 'Basculante, 1 folha', J2: 'Basculante, 1 folha', J3: 'Basculante, 1 folha', J4: 'Basculante, 1 folha', J5: 'Basculante, 1 folha', J6: 'De correr, 2 folhas', J7: 'De correr, 2 folhas', J8: 'De correr, 4 folhas', J9: 'Vidro, 3 folhas', JN: 'Pano de vidro da escada', P1: 'Madeira lisa, de abrir', P2: 'Madeira lisa, de abrir', P3: 'Madeira, de correr', P4: 'Pivotante em ACM', P5: 'Portão metálico vazado', P6: 'Vidro, de correr', P7: 'Vidro, de correr', P8: 'Vidro, de correr', P9: 'Vidro, de correr', P10: 'Vidro, de correr', P11: 'Portão de aço vazado', P12: 'Portão de aço vazado', P13: 'Portão de aço pintado', P14: 'Porta do elevador' };
