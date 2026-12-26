export interface Club { id: string; name: string; short: string; carry: number; loft: number; roll: number; kind: 'driver' | 'wood' | 'hybrid' | 'iron' | 'wedge' | 'putter'; }
const c = (id: string, name: string, short: string, carry: number, loft: number, roll: number, kind: Club['kind']): Club => ({ id, name, short, carry, loft, roll, kind });
export const CLUBS: Club[] = [
  c('dr', 'Driver', 'D', 270, 12, 22, 'driver'), c('md', 'Mini driver', 'MD', 255, 13, 20, 'driver'), c('3w', '3 wood', '3W', 240, 14, 17, 'wood'), c('5w', '5 wood', '5W', 225, 16, 14, 'wood'), c('7w', '7 wood', '7W', 214, 18, 11, 'wood'),
  c('3h', '3 hybrid', '3H', 208, 17, 11, 'hybrid'), c('4h', '4 hybrid', '4H', 198, 19, 9, 'hybrid'), c('4i', '4 iron', '4', 192, 18, 10, 'iron'), c('5i', '5 iron', '5', 184, 20, 8, 'iron'), c('6i', '6 iron', '6', 172, 22, 7, 'iron'), c('7i', '7 iron', '7', 160, 24, 6, 'iron'), c('8i', '8 iron', '8', 148, 27, 5, 'iron'), c('9i', '9 iron', '9', 136, 30, 4, 'iron'),
  c('pw', 'Pitching wedge', 'PW', 122, 33, 3, 'wedge'), c('gw', 'Gap wedge', 'GW', 108, 37, 2, 'wedge'), c('sw', 'Sand wedge', 'SW', 92, 42, 1, 'wedge'), c('lw', 'Lob wedge', 'LW', 74, 48, 0, 'wedge'), c('pt', 'Putter', 'P', 0, 0, 0, 'putter')];
export const PUTTER = CLUBS.length - 1;
export const DEFAULT_BAG = [0, 2, 3, 5, 6, 8, 9, 10, 11, 12, 13, 15, 16, 17];
