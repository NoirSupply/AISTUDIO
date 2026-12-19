export type CourseName =
  | 'Física'
  | 'Química'
  | 'Álgebra'
  | 'Aritmética'
  | 'Geometría'
  | 'Trigonometría';

export type WeekCode = 'S14' | 'S15' | 'S16';
export type LabGroup = 'Animados' | 'Ejercicios';

export interface LabItem {
  file: string;
  short: string;
  course: CourseName;
  week: WeekCode;
  group: LabGroup;
  kind?: 'ejercicio';
  source?: string;
  title: string;
  summary: string;
  keywords: string[];
}

export interface LabCoreAPI {
  catalog: readonly LabItem[];
  normalizeText: (input: string) => string;
  getRecent: () => string[];
  recordRecent: (file: string) => string[];
  clearRecent: () => void;
  stripHtml: (file: string) => string;
}

declare global {
  interface Window {
    __LAB_CORE__?: LabCoreAPI;
  }
}

export const RECENT_STORAGE_KEY = 'uni_labs_recent_v1';
export const MAX_RECENT = 3;

export const COURSES: readonly CourseName[] = [
  'Física',
  'Química',
  'Álgebra',
  'Aritmética',
  'Geometría',
  'Trigonometría',
];

export const LAB_CATALOG: readonly LabItem[] = [
  {
    file: 'fisica_s16_fem_potencial_lab.html',
    short: 'Física S16',
    course: 'Física',
    week: 'S16',
    group: 'Animados',
    title: 'Fuerza Electromotriz (FEM), Resistencia Interna y Potencial',
    summary: 'Fuente real (ε, r), sentido de electrones vs. corriente, mapa de mayor/menor potencial y caídas en resistencias externas.',
    keywords: ['fem', 'fuerza electromotriz', 'resistencia interna', 'bornes', 'potencial', 'caida', 'voltaje', 'electrones', 'corriente', 'kirchhoff', 'cortocircuito'],
  },
  {
    file: 'fisica_s16_corriente_drude_lab.html',
    short: 'Física S16',
    course: 'Física',
    week: 'S16',
    group: 'Animados',
    title: 'Corriente Eléctrica, Ley de Ohm y Modelo de Drude',
    summary: 'Arrastre electrónico en la red cristalina, resistividad térmica, estiramiento y curva I vs. ΔV.',
    keywords: ['corriente electrica', 'ohm', 'drude', 'resistividad', 'pouillet', 'temperatura', 'arrastre', 'densidad'],
  },
  {
    file: 'fisica_s15_capacitores_lab.html',
    short: 'Física S15',
    course: 'Física',
    week: 'S15',
    group: 'Animados',
    title: 'Capacitores, Dieléctricos y Asociación',
    summary: 'Placas paralelas, dieléctrico deslizante, asociación serie/paralelo y energía almacenada.',
    keywords: [
      'capacitor',
      'condensador',
      'dielectrico',
      'kappa',
      'bateria',
      'aislado',
      'serie',
      'paralelo',
      'energia',
      'placas',
      'carga',
      'voltaje',
    ],
  },
  {
    file: 'fisica_s14_energia_potencial_lab.html',
    short: 'Física S14',
    course: 'Física',
    week: 'S14',
    group: 'Animados',
    title: 'Energía Potencial Eléctrica y Conservación',
    summary: 'Trabajo eléctrico, energía potencial entre cargas y conservación de energía mecánica.',
    keywords: [
      'energia potencial',
      'conservacion',
      'trabajo',
      'coulomb',
      'cargas',
      'trayectoria',
      'mecanica',
      'cinetica',
      'electrostatica',
    ],
  },
  {
    file: 'fisica_s14_campo_potencial_lab.html',
    short: 'Física S14',
    course: 'Física',
    week: 'S14',
    group: 'Animados',
    title: 'Campo Eléctrico, Potencial y Equipotenciales',
    summary: 'Líneas de campo, superficies equipotenciales y gradiente eléctrico en tiempo real.',
    keywords: [
      'campo electrico',
      'potencial',
      'equipotenciales',
      'dipolo',
      'carga puntual',
      'uniforme',
      'lineas de campo',
      'radial',
      'electrostatica',
    ],
  },
  {
    file: 'quimica_s16_faraday_electrolisis_lab.html',
    short: 'Química S16',
    course: 'Química',
    week: 'S16',
    group: 'Animados',
    title: 'Electrólisis y Leyes de Faraday',
    summary: 'Celdas electrolíticas DC, competencia con agua en solución acuosa y 1.ª/2.ª Ley de Faraday.',
    keywords: ['electrolisis', 'faraday', 'anodo', 'catodo', 'cuba', 'serie', 'masa equivalente', 'carga', 'coulombs'],
  },
  {
    file: 'quimica_s16_celdas_galvanicas_lab.html',
    short: 'Química S16',
    course: 'Química',
    week: 'S16',
    group: 'Animados',
    title: 'Celdas Galvánicas, Pilas Voltaicas y Nernst',
    summary: 'Pila Daniell, pares Zn–Ag/Cu–Ag/Mg–Cu, puente salino KNO₃, ecuación de Nernst y escala de potenciales E°.',
    keywords: ['galvanica', 'voltaica', 'pila', 'daniell', 'nernst', 'potencial', 'reduccion', 'puente salino', 'anodo', 'catodo', 'gibbs'],
  },
  {
    file: 'quimica_s14_equilibrio_le_chatelier_lab.html',
    short: 'Química S14',
    course: 'Química',
    week: 'S14',
    group: 'Animados',
    title: 'Equilibrio Químico y Le Chatelier',
    summary: 'Perturbaciones por presión, temperatura y concentración frente al cociente de reacción.',
    keywords: [
      'equilibrio',
      'le chatelier',
      'haber',
      'amoniaco',
      'nh3',
      'kc',
      'qc',
      'catalizador',
      'presion',
      'volumen',
      'temperatura',
      'exotermica',
    ],
  },
  {
    file: 'quimica_s15_ph_titulacion_lab.html',
    short: 'Química S15',
    course: 'Química',
    week: 'S15',
    group: 'Animados',
    title: 'Escala pH/pOH y Titulación Ácido–Base',
    summary: 'Curvas de valoración ácido-base, punto de equivalencia y zona amortiguadora.',
    keywords: [
      'ph',
      'poh',
      'titulacion',
      'acido',
      'base',
      'naoh',
      'hcl',
      'equivalencia',
      'neutralizacion',
      'indicador',
    ],
  },
  {
    file: 'algebra_s16_inecuaciones_2var_lab.html',
    short: 'Álgebra S16',
    course: 'Álgebra',
    week: 'S16',
    group: 'Animados',
    title: 'Sistemas de Inecuaciones en ℝ² y ℤ²',
    summary: 'Fronteras sólidas y punteadas, región factible, conteo entero en ℤ² y restricciones no lineales.',
    keywords: ['inecuaciones', 'dos variables', 'region factible', 'frontera', 'reticula', 'enteros', 'rouche', 'gauss'],
  },
  {
    file: 'algebra_s15_sistemas_lineales_lab.html',
    short: 'Álgebra S15',
    course: 'Álgebra',
    week: 'S15',
    group: 'Animados',
    title: 'Sistemas Lineales 2×2 y Regla de Cramer',
    summary: 'Interpretación geométrica de rectas 2×2, determinantes y compatibilidad del sistema.',
    keywords: [
      'sistemas lineales',
      'cramer',
      'determinante',
      'compatible',
      'incompatible',
      'indeterminado',
      'paralelas',
      'rectas',
      '2x2',
      'matrices',
    ],
  },
  {
    file: 'aritmetica_s16_euclides_fcsf_lab.html',
    short: 'Aritmética S16',
    course: 'Aritmética',
    week: 'S16',
    group: 'Animados',
    title: 'Algoritmo de Euclides, MCD/MCM y FCSF',
    summary: 'Teselado geométrico de Euclides, división por defecto, Bézout y fracción continua simple finita.',
    keywords: ['euclides', 'mcd', 'mcm', 'fraccion continua', 'fcsf', 'bezout', 'division defecto', 'aritmetica'],
  },
  {
    file: 'aritmetica_s15_primos_euler_lab.html',
    short: 'Aritmética S15',
    course: 'Aritmética',
    week: 'S15',
    group: 'Animados',
    title: 'Primos, Divisores y Función φ(N)',
    summary: 'Descomposición canónica, cantidad y suma de divisores y función indicatriz de Euler.',
    keywords: [
      'primos',
      'divisores',
      'euler',
      'phi',
      'totiente',
      'pesi',
      'coprimos',
      'potencias',
      'modulo',
      'canonica',
      'cd',
    ],
  },
  {
    file: 'aritmetica_s14_divisibilidad_lab.html',
    short: 'Aritmética S14',
    course: 'Aritmética',
    week: 'S14',
    group: 'Animados',
    title: 'Divisibilidad, Restos Potenciales y Diofánticas',
    summary: 'División inexacta, conteo de múltiplos, Newton y gaussiano, Arquímedes, criterios base 10/n y ecuación diofántica.',
    keywords: [
      'divisibilidad',
      'multiplos',
      'defecto',
      'exceso',
      'newton',
      'gaussiano',
      'arquimedes',
      'criterios',
      'base n',
      'diofantica',
      'aritmetica',
    ],
  },
  {
    file: 'geometria_s14_triedro_t3p_lab.html',
    short: 'Geometría S14',
    course: 'Geometría',
    week: 'S14',
    group: 'Animados',
    title: 'Triedro y Teorema de las Tres Perpendiculares',
    summary: 'Ángulos diedros, caras del triedro y proyección ortogonal en el espacio.',
    keywords: [
      'triedro',
      't3p',
      'tres perpendiculares',
      'espacio',
      'bisectriz',
      'diedro',
      'proyeccion',
      'perpendicular',
      '3d',
    ],
  },
  {
    file: 'geometria_s15_poliedros_euler_lab.html',
    short: 'Geometría S15',
    course: 'Geometría',
    week: 'S15',
    group: 'Animados',
    title: 'Poliedros Regulares, Conjugados y Euler',
    summary: 'Relación de Euler para caras, vértices y aristas en poliedros convexos y regulares.',
    keywords: [
      'poliedros',
      'euler',
      'platonicos',
      'tetraedro',
      'hexaedro',
      'cubo',
      'octaedro',
      'dodecaedro',
      'icosaedro',
      'conjugado',
      'dual',
      'caras',
      'vertices',
      'aristas',
    ],
  },
  {
    file: 'geometria_s16_prisma_tronco_lab.html',
    short: 'Geometría S16',
    course: 'Geometría',
    week: 'S16',
    group: 'Animados',
    title: 'Prisma Oblicuo, Sección Recta y Tronco',
    summary: 'Visor 3D de prisma oblicuo, sección recta perpendicular a las aristas y tronco de prisma triangular.',
    keywords: ['prisma oblicuo', 'seccion recta', 'tronco prisma', 'volumen', 'arista lateral', 'altura', '3d'],
  },
  {
    file: 'geometria_s16_octaedro_caras_lab.html',
    short: 'Geometría S16',
    course: 'Geometría',
    week: 'S16',
    group: 'Ejercicios',
    kind: 'ejercicio',
    source: 'P11',
    title: 'Octaedro Regular: Distancia entre Caras',
    summary: 'Distancia entre caras paralelas EAB y FCD mediante rombo EMFN de apotemas y altura d = ℓ√6/3.',
    keywords: ['octaedro regular', 'caras paralelas', 'distancia', 'rombo', 'apotema', '3d'],
  },
  {
    file: 'geometria_s16_octaedro_angulo_lab.html',
    short: 'Geometría S16',
    course: 'Geometría',
    week: 'S16',
    group: 'Ejercicios',
    kind: 'ejercicio',
    source: '2017-II (P13)',
    title: 'Octaedro Regular: Ángulo entre Alabeadas',
    summary: 'Ángulo entre DM y AN mediante paralelogramo AMQN y Ley de Cosenos en △DMQ.',
    keywords: ['octaedro regular', 'alabeadas', 'angulo', 'paralelogramo', 'ley cosenos', 'arccos 5/6'],
  },
  {
    file: 'trigonometria_s16_cuadrilateros_area_lab.html',
    short: 'Trigonometría S16',
    course: 'Trigonometría',
    week: 'S16',
    group: 'Animados',
    title: 'Área de Regiones Cuadrangulares',
    summary: 'Fórmula de Bretschneider, cuadriláteros inscriptibles (Brahmagupta), Pitot y bicéntricos.',
    keywords: ['cuadrilateros', 'area', 'bretschneider', 'brahmagupta', 'pitot', 'bicentrico', 'inscriptible', 'circunscriptible'],
  },
  {
    file: 'trigonometria_s14_oblicuangulos_lab.html',
    short: 'Trigonometría S14',
    course: 'Trigonometría',
    week: 'S14',
    group: 'Animados',
    title: 'Triángulos Oblicuángulos y Caso Ambiguo',
    summary: 'Ley de senos y cosenos con análisis geométrico del caso ambiguo lado-lado-ángulo.',
    keywords: [
      'oblicuangulos',
      'caso ambiguo',
      'lla',
      'ley de senos',
      'altura',
      'triangulo',
      'solucion unica',
      'dos triangulos',
    ],
  },
  {
    file: 'trigonometria_s15_areas_triangulares_lab.html',
    short: 'Trigonometría S15',
    course: 'Trigonometría',
    week: 'S15',
    group: 'Animados',
    title: 'Áreas de Regiones Triangulares',
    summary: 'Fórmulas trigonométricas, Herón, inradio y circunradio para áreas triangulares.',
    keywords: [
      'areas',
      'heron',
      'inradio',
      'circunradio',
      'exradio',
      'semiperimetro',
      'triangulo',
      'seno',
      'region triangular',
    ],
  },
];

export function stripHtml(file: string): string {
  return (file || '').toLowerCase().replace(/\.html$/i, '');
}

export function normalizeText(input: string): string {
  return (input || '')
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
}

export function getRecent(): string[] {
  try {
    const raw = window.localStorage.getItem(RECENT_STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    const valid = new Set(LAB_CATALOG.map((l) => l.file));
    return parsed
      .filter((f): f is string => typeof f === 'string' && valid.has(f))
      .slice(0, MAX_RECENT);
  } catch {
    return [];
  }
}

export function recordRecent(file: string): string[] {
  const valid = LAB_CATALOG.some((l) => l.file === file);
  if (!valid) return getRecent();
  const next = [file, ...getRecent().filter((f) => f !== file)].slice(0, MAX_RECENT);
  try {
    window.localStorage.setItem(RECENT_STORAGE_KEY, JSON.stringify(next));
  } catch {
    // Ignore storage errors (private mode / quota)
  }
  return next;
}

export function clearRecent(): void {
  try {
    window.localStorage.removeItem(RECENT_STORAGE_KEY);
  } catch {
    // Ignore storage errors
  }
}

export function matchesLabQuery(lab: LabItem, rawQuery: string): boolean {
  const q = normalizeText(rawQuery);
  if (!q) return true;
  const haystack = normalizeText(
    [lab.title, lab.course, lab.week, lab.short, lab.group, lab.summary, ...lab.keywords].join(' ')
  );
  return q.split(' ').every((token) => haystack.includes(token));
}

export function initLabCoreGlobal(): LabCoreAPI {
  const api: LabCoreAPI = {
    catalog: LAB_CATALOG,
    normalizeText,
    getRecent,
    recordRecent,
    clearRecent,
    stripHtml,
  };
  if (typeof window !== 'undefined') {
    window.__LAB_CORE__ = api;
  }
  return api;
}
