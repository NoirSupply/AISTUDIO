import React, { useEffect, useMemo, useRef, useState } from 'react';
import { ArrowLeft, ChevronDown, ExternalLink, RotateCcw, Search, WifiOff, X } from 'lucide-react';
import { LAB_CATALOG, LabItem, matchesLabQuery } from '../core/labCore';

interface LabPreviewViewProps {
  activeFile: string;
  isOffline: boolean;
  compactFrame: boolean;
  onBackToCatalog: () => void;
  onSelectLab: (file: string) => void;
}

interface SliderSpec {
  id: string;
  label: string;
  unit: string;
  color: string;
  min: number;
  max: number;
  step: number;
  defaultValue: number;
}

interface LabPresetConfig {
  modes: string[];
  sliders: SliderSpec[];
  stageTitle: string;
}

const LAB_CONFIGS: Record<string, LabPresetConfig> = {
  'fisica_s14_campo_potencial_lab.html': {
    modes: ['Carga puntual', 'Dipolo (+Q / −Q)', 'Campo uniforme'],
    sliders: [
      { id: 'q', label: 'Fuente Q', unit: 'µC', color: '#f59e0b', min: -8, max: 8, step: 0.5, defaultValue: 4 },
      { id: 'q0', label: 'Prueba q₀', unit: 'µC', color: '#60a5fa', min: -4, max: 4, step: 0.5, defaultValue: 1 },
      { id: 'r', label: 'Distancia r', unit: 'm', color: '#34d399', min: 0.8, max: 4.0, step: 0.1, defaultValue: 2.0 },
      { id: 'th', label: 'Ángulo θ', unit: '°', color: '#a78bfa', min: 0, max: 360, step: 5, defaultValue: 35 },
      { id: 'sc', label: 'Escala', unit: '×', color: '#e4e4e7', min: 0.5, max: 2.0, step: 0.1, defaultValue: 1.0 },
    ],
    stageTitle: 'CAMPO RADIAL, POTENCIAL Y EQUIPOTENCIALES',
  },
  'quimica_s14_equilibrio_le_chatelier_lab.html': {
    modes: ['Equilibrio', 'Catalizador: ON'],
    sliders: [
      { id: 'n2', label: 'N₂', unit: 'mol', color: '#60a5fa', min: 0.5, max: 5, step: 0.1, defaultValue: 2.0 },
      { id: 'h2', label: 'H₂', unit: 'mol', color: '#e4e4e7', min: 0.5, max: 6, step: 0.1, defaultValue: 2.0 },
      { id: 'nh3', label: 'NH₃', unit: 'mol', color: '#34d399', min: 0.2, max: 5, step: 0.1, defaultValue: 2.0 },
      { id: 'v', label: 'Volumen V', unit: 'L', color: '#a78bfa', min: 1.0, max: 5.0, step: 0.2, defaultValue: 2.0 },
      { id: 't', label: 'Temp. T (ΔH<0)', unit: 'K', color: '#f59e0b', min: 350, max: 750, step: 10, defaultValue: 500 },
    ],
    stageTitle: 'REACTOR: N₂ + 3 H₂ ⇌ 2 NH₃ + calor',
  },
  'fisica_s15_capacitores_lab.html': {
    modes: ['1. Batería (ΔV cte)', '2. Aislado (Q cte)', '3. Serie vs. Paralelo'],
    sliders: [
      { id: 'd', label: 'Separación d', unit: 'mm', color: '#60a5fa', min: 1.0, max: 4.0, step: 0.1, defaultValue: 2.0 },
      { id: 'k', label: 'Dieléctrico κ', unit: '', color: '#34d399', min: 1.0, max: 5.0, step: 0.1, defaultValue: 1.8 },
      { id: 'v', label: 'Fuente ΔV', unit: 'V', color: '#f59e0b', min: 6, max: 24, step: 1, defaultValue: 12 },
    ],
    stageTitle: 'CAPACITOR DE PLACAS PARALELAS Y DIELÉCTRICO',
  },
  'fisica_s14_energia_potencial_lab.html': {
    modes: ['1. Par Q1, q2', '2. Sistema 3 cargas', '3. Trayectoria y W'],
    sliders: [
      { id: 'q1', label: 'Carga Q₁', unit: 'µC', color: '#f59e0b', min: -6, max: 6, step: 0.5, defaultValue: 4.0 },
      { id: 'q2', label: 'Carga q₂', unit: 'µC', color: '#60a5fa', min: -6, max: 6, step: 0.5, defaultValue: 2.0 },
      { id: 'r', label: 'Distancia r', unit: 'm', color: '#34d399', min: 0.5, max: 3.5, step: 0.1, defaultValue: 1.5 },
      { id: 'v0', label: 'Rapidez v₀', unit: 'm/s', color: '#a78bfa', min: 0, max: 12, step: 0.5, defaultValue: 2.0 },
    ],
    stageTitle: 'ENERGÍA POTENCIAL ELÉCTRICA Y CONSERVACIÓN',
  },
  'quimica_s15_ph_titulacion_lab.html': {
    modes: ['Ácido inicial', 'Antes P.E.', 'Equivalencia', 'Exceso base'],
    sliders: [
      { id: 'vol', label: 'NaOH 0,1 M', unit: 'mL', color: '#34d399', min: 0, max: 50, step: 0.5, defaultValue: 25 },
    ],
    stageTitle: 'CURVA DE TITULACIÓN ÁCIDO–BASE (HCl + NaOH)',
  },
  'algebra_s15_sistemas_lineales_lab.html': {
    modes: ['Comp. Determinado', 'Indeterminado', 'Incompatible'],
    sliders: [
      { id: 'a2', label: 'Coef. a₂', unit: '', color: '#60a5fa', min: -4, max: 4, step: 0.5, defaultValue: 1 },
      { id: 'b2', label: 'Coef. b₂', unit: '', color: '#34d399', min: -4, max: 4, step: 0.5, defaultValue: -1 },
      { id: 'c2', label: 'Término c₂', unit: '', color: '#f59e0b', min: -6, max: 6, step: 0.5, defaultValue: 1 },
    ],
    stageTitle: 'SISTEMAS LINEALES 2×2 Y REGLA DE CRAMER',
  },
  'aritmetica_s15_primos_euler_lab.html': {
    modes: ['N = 12', 'N = 36', 'N = 72', 'Ciclo Euler'],
    sliders: [
      { id: 'base', label: 'Base PESI a', unit: '', color: '#60a5fa', min: 2, max: 11, step: 1, defaultValue: 5 },
    ],
    stageTitle: 'PRIMOS, DIVISORES Y FUNCIÓN φ(N)',
  },
  'aritmetica_s14_divisibilidad_lab.html': {
    modes: ['1. División y conteo', '2. Newton y restos', '3. Criterios y base n', '4. Diofántica'],
    sliders: [
      { id: 'p1', label: 'Entero A / N', unit: '', color: '#60a5fa', min: 10, max: 120, step: 1, defaultValue: 59 },
      { id: 'p2', label: 'Módulo B', unit: '', color: '#38bdf8', min: 2, max: 15, step: 1, defaultValue: 8 },
      { id: 'p3', label: 'Segundo b', unit: '', color: '#a78bfa', min: 2, max: 15, step: 1, defaultValue: 6 },
      { id: 'p4', label: 'Residuo ±x', unit: '', color: '#34d399', min: 0, max: 14, step: 1, defaultValue: 3 },
    ],
    stageTitle: 'DIVISIBILIDAD, RESTOS POTENCIALES Y ECUACIÓN DIOFÁNTICA',
  },
  'geometria_s14_triedro_t3p_lab.html': {
    modes: ['Todo', '1. △OHA', '2. △OMH', '3. T3P'],
    sliders: [
      { id: 'rot', label: 'Vista 3D', unit: '°', color: '#60a5fa', min: -40, max: 40, step: 2, defaultValue: 0 },
    ],
    stageTitle: 'TRIEDRO Y TEOREMA DE LAS TRES PERPENDICULARES',
  },
  'geometria_s15_poliedros_euler_lab.html': {
    modes: ['Tetraedro', 'Hexaedro', 'Octaedro', 'Dodecaedro', 'Icosaedro'],
    sliders: [
      { id: 'rot', label: 'Rotación', unit: '°', color: '#34d399', min: 0, max: 360, step: 5, defaultValue: 30 },
    ],
    stageTitle: 'POLIEDROS REGULARES, CONJUGADOS Y EULER (C+V=A+2)',
  },
  'trigonometria_s14_oblicuangulos_lab.html': {
    modes: ['Única (a ≥ b)', 'Ambiguo (2Δ)', 'Rectángulo', 'Sin Δ'],
    sliders: [
      { id: 'angA', label: 'Ángulo A', unit: '°', color: '#f59e0b', min: 15, max: 75, step: 1, defaultValue: 30 },
      { id: 'ladoA', label: 'Lado a', unit: 'u', color: '#60a5fa', min: 1.5, max: 8.5, step: 0.1, defaultValue: 4.2 },
    ],
    stageTitle: 'TRIÁNGULOS OBLICUÁNGULOS Y CASO AMBIGUO (LLA)',
  },
  'trigonometria_s15_areas_triangulares_lab.html': {
    modes: ['½ab·sen(C)', 'Herón', 'Inradio p·r', 'R y ra'],
    sliders: [
      { id: 'angC', label: 'Ángulo C', unit: '°', color: '#f59e0b', min: 20, max: 140, step: 1, defaultValue: 60 },
      { id: 'sideB', label: 'Base b', unit: 'u', color: '#34d399', min: 3, max: 10, step: 0.2, defaultValue: 6 },
    ],
    stageTitle: 'ÁREAS DE REGIONES TRIANGULARES',
  },
};

function getConfig(file: string): LabPresetConfig {
  return LAB_CONFIGS[file] || LAB_CONFIGS['fisica_s14_campo_potencial_lab.html'];
}

export const LabPreviewView: React.FC<LabPreviewViewProps> = ({
  activeFile,
  isOffline,
  compactFrame,
  onBackToCatalog,
  onSelectLab,
}) => {
  const curItem: LabItem = useMemo(
    () => LAB_CATALOG.find((it) => it.file === activeFile) || LAB_CATALOG[2],
    [activeFile]
  );

  const config = useMemo(() => getConfig(curItem.file), [curItem.file]);
  const [activeMode, setActiveMode] = useState(0);
  const [values, setValues] = useState<Record<string, number>>({});
  const [menuOpen, setMenuOpen] = useState(false);
  const [menuQuery, setMenuQuery] = useState('');

  const switcherRef = useRef<HTMLDivElement>(null);
  const menuSearchRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    setActiveMode(0);
    const initial: Record<string, number> = {};
    config.sliders.forEach((s) => {
      initial[s.id] = s.defaultValue;
    });
    setValues(initial);
  }, [config]);

  useEffect(() => {
    if (!menuOpen) return;
    const timer = window.setTimeout(() => menuSearchRef.current?.focus(), 20);
    const onOutside = (e: MouseEvent) => {
      if (switcherRef.current && !switcherRef.current.contains(e.target as Node)) {
        setMenuOpen(false);
      }
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setMenuOpen(false);
    };
    document.addEventListener('mousedown', onOutside);
    document.addEventListener('keydown', onKey);
    return () => {
      window.clearTimeout(timer);
      document.removeEventListener('mousedown', onOutside);
      document.removeEventListener('keydown', onKey);
    };
  }, [menuOpen]);

  const filteredMenuLabs = useMemo(
    () => LAB_CATALOG.filter((it) => matchesLabQuery(it, menuQuery)),
    [menuQuery]
  );

  const handleReset = () => {
    setActiveMode(0);
    const next: Record<string, number> = {};
    config.sliders.forEach((s) => {
      next[s.id] = s.defaultValue;
    });
    setValues(next);
  };

  const getVal = (id: string, fallback: number) =>
    values[id] !== undefined ? values[id] : fallback;

  // Live summary line for the selected lab
  const liveNote = useMemo(() => {
    if (curItem.file === 'fisica_s14_campo_potencial_lab.html') {
      const q = getVal('q', 4);
      const r = getVal('r', 2);
      const eVal = (9 * Math.abs(q)) / (r * r);
      const vVal = (9 * q) / r;
      return `|E| = ${eVal.toFixed(1)} kN/C · V = ${vVal >= 0 ? '+' : ''}${vVal.toFixed(1)} kV`;
    }
    if (curItem.file === 'quimica_s14_equilibrio_le_chatelier_lab.html') {
      const n2 = getVal('n2', 2);
      const h2 = getVal('h2', 2);
      const nh3 = getVal('nh3', 2);
      const v = getVal('v', 2);
      const qc = ((nh3 / v) ** 2) / ((n2 / v) * (h2 / v) ** 3);
      const t = getVal('t', 500);
      const kc = 1.6 * Math.exp((500 - t) / 180);
      const dir = qc < kc * 0.95 ? '→ hacia NH₃' : qc > kc * 1.05 ? '← hacia N₂+H₂' : '⇌ en equilibrio';
      return `Qc = ${qc.toFixed(2)} · Kc = ${kc.toFixed(2)} · ${dir}`;
    }
    if (curItem.file === 'fisica_s15_capacitores_lab.html') {
      const d = getVal('d', 2);
      const k = getVal('k', 1.8);
      const dv = getVal('v', 12);
      const c = (12 * k) / d;
      const q = c * dv;
      const u = 0.5 * c * dv * dv;
      return `C = ${c.toFixed(1)} µF · Q = ${q.toFixed(0)} µC · U = ${u.toFixed(0)} µJ`;
    }
    if (curItem.file === 'quimica_s15_ph_titulacion_lab.html') {
      const vol = getVal('vol', 25);
      let ph = 7;
      if (vol < 25) {
        const h = ((25 - vol) * 0.1) / (25 + vol);
        ph = -Math.log10(Math.max(h, 1e-7));
      } else if (vol > 25) {
        const oh = ((vol - 25) * 0.1) / (25 + vol);
        ph = 14 + Math.log10(Math.max(oh, 1e-7));
      }
      return `V(NaOH) = ${vol.toFixed(1)} mL · pH = ${ph.toFixed(2)} · pOH = ${(14 - ph).toFixed(2)}`;
    }
    if (curItem.file === 'geometria_s15_poliedros_euler_lab.html') {
      const solids = [
        { c: 4, v: 4, a: 6 },
        { c: 6, v: 8, a: 12 },
        { c: 8, v: 6, a: 12 },
        { c: 12, v: 20, a: 30 },
        { c: 20, v: 12, a: 30 },
      ];
      const s = solids[activeMode] || solids[0];
      return `C = ${s.c} · V = ${s.v} · A = ${s.a} · C + V = A + 2 (${s.c + s.v} = ${s.a + 2})`;
    }
    return `${curItem.course} ${curItem.week} · Modo: ${config.modes[activeMode] || config.modes[0]}`;
  }, [curItem, values, activeMode, config]);

  // Interactive SVG stage matching AMOLED aesthetics
  const renderStageSVG = () => {
    if (curItem.file === 'fisica_s14_campo_potencial_lab.html') {
      const q = getVal('q', 4);
      const r = getVal('r', 2);
      const th = (getVal('th', 35) * Math.PI) / 180;
      const sc = getVal('sc', 1);
      const cx = 270;
      const cy = 128;
      const px = cx + Math.cos(th) * r * 36 * sc;
      const py = cy - Math.sin(th) * r * 36 * sc;
      const isDipole = activeMode === 1;
      const isUniform = activeMode === 2;

      return (
        <svg viewBox="0 0 540 256" className="h-auto w-full block" aria-label="Simulación interactiva de campo y potencial">
          <rect x="4" y="4" width="532" height="248" rx="7" fill="#050507" stroke="rgba(255,255,255,0.12)" strokeWidth="1.2" />
          {isUniform ? (
            <>
              <rect x="76" y="34" width="14" height="188" rx="3" fill="rgba(245,158,11,0.22)" stroke="#f59e0b" strokeWidth="1.5" />
              <rect x="450" y="34" width="14" height="188" rx="3" fill="rgba(96,165,250,0.22)" stroke="#60a5fa" strokeWidth="1.5" />
              {[58, 92, 128, 164, 198].map((y) => (
                <g key={y}>
                  <line x1="98" y1={y} x2="438" y2={y} stroke="rgba(228,228,231,0.34)" strokeWidth="1.3" />
                  <polygon points={`442,${y} 433,${y - 4} 433,${y + 4}`} fill="#e4e4e7" opacity="0.7" />
                </g>
              ))}
              {[155, 225, 295, 365].map((x) => (
                <line key={x} x1={x} y1="30" x2={x} y2="226" stroke="rgba(52,211,153,0.32)" strokeDasharray="4 4" strokeWidth="1.1" />
              ))}
            </>
          ) : (
            <>
              {[38, 68, 98, 128].map((rad) => (
                <circle
                  key={rad}
                  cx={isDipole ? cx - 68 : cx}
                  cy={cy}
                  r={rad * sc}
                  fill="none"
                  stroke="rgba(52,211,153,0.28)"
                  strokeDasharray="4 4"
                  strokeWidth="1.1"
                />
              ))}
              {Array.from({ length: 12 }).map((_, i) => {
                const a = (i * Math.PI * 2) / 12;
                const ox = isDipole ? cx - 68 : cx;
                return (
                  <line
                    key={i}
                    x1={ox + Math.cos(a) * 18}
                    y1={cy + Math.sin(a) * 18}
                    x2={ox + Math.cos(a) * 116}
                    y2={cy + Math.sin(a) * 116}
                    stroke="rgba(245,158,11,0.28)"
                    strokeWidth="1.2"
                  />
                );
              })}
              <circle cx={isDipole ? cx - 68 : cx} cy={cy} r="15" fill={q >= 0 ? 'rgba(245,158,11,0.24)' : 'rgba(96,165,250,0.24)'} stroke={q >= 0 ? '#f59e0b' : '#60a5fa'} strokeWidth="2" />
              <text x={isDipole ? cx - 68 : cx} y={cy + 4} textAnchor="middle" fill="#ffffff" fontSize="12" fontWeight="700">
                {q >= 0 ? '+Q' : '−Q'}
              </text>
              {isDipole && (
                <>
                  <circle cx={cx + 68} cy={cy} r="15" fill="rgba(96,165,250,0.24)" stroke="#60a5fa" strokeWidth="2" />
                  <text x={cx + 68} y={cy + 4} textAnchor="middle" fill="#ffffff" fontSize="12" fontWeight="700">
                    −Q
                  </text>
                </>
              )}
            </>
          )}
          <circle cx={Math.max(40, Math.min(500, px))} cy={Math.max(30, Math.min(226, py))} r="8" fill="#60a5fa" stroke="#000000" strokeWidth="2" />
          <text x={Math.max(40, Math.min(488, px + 14))} y={Math.max(34, Math.min(226, py + 4))} fill="#93c5fd" fontSize="11.5" fontFamily="ui-monospace, monospace">
            q₀
          </text>
        </svg>
      );
    }

    if (curItem.file === 'quimica_s14_equilibrio_le_chatelier_lab.html') {
      const v = getVal('v', 2);
      const t = getVal('t', 500);
      const n2 = Math.round(getVal('n2', 2) * 3);
      const nh3 = Math.round(getVal('nh3', 2) * 3);
      const chamberWidth = Math.round(240 + (v - 1) * 52);
      const heatRatio = (t - 350) / 400;
      return (
        <svg viewBox="0 0 540 256" className="h-auto w-full block" aria-label="Reactor de equilibrio químico">
          <rect x="4" y="4" width="532" height="248" rx="7" fill="#050507" stroke="rgba(255,255,255,0.12)" strokeWidth="1.2" />
          <rect
            x="40"
            y="36"
            width={chamberWidth}
            height="182"
            rx="6"
            fill={`rgba(245, 158, 11, ${(0.03 + heatRatio * 0.1).toFixed(3)})`}
            stroke="rgba(255,255,255,0.22)"
            strokeWidth="1.5"
          />
          <rect x={40 + chamberWidth} y="36" width="12" height="182" rx="3" fill="#a78bfa" opacity="0.7" />
          <text x={40 + chamberWidth / 2} y="26" textAnchor="middle" fill="#a1a1aa" fontSize="11" fontFamily="ui-monospace, monospace">
            V = {v.toFixed(1)} L · T = {t} K {activeMode === 1 ? '· Catalizador ON' : ''}
          </text>
          {Array.from({ length: n2 }).map((_, i) => (
            <circle
              key={`n2-${i}`}
              cx={64 + ((i * 53) % (chamberWidth - 36))}
              cy={58 + ((i * 37) % 138)}
              r="7"
              fill="rgba(96,165,250,0.3)"
              stroke="#60a5fa"
              strokeWidth="1.6"
            />
          ))}
          {Array.from({ length: nh3 }).map((_, i) => (
            <circle
              key={`nh3-${i}`}
              cx={72 + ((i * 67 + 20) % (chamberWidth - 40))}
              cy={66 + ((i * 43 + 18) % 134)}
              r="8"
              fill="rgba(52,211,153,0.28)"
              stroke="#34d399"
              strokeWidth="1.6"
            />
          ))}
        </svg>
      );
    }

    if (curItem.file === 'fisica_s15_capacitores_lab.html') {
      const d = getVal('d', 2);
      const k = getVal('k', 1.8);
      const gap = 36 + d * 24;
      const topY = 128 - gap / 2;
      const botY = 128 + gap / 2;
      return (
        <svg viewBox="0 0 540 256" className="h-auto w-full block" aria-label="Capacitor de placas paralelas">
          <rect x="4" y="4" width="532" height="248" rx="7" fill="#050507" stroke="rgba(255,255,255,0.12)" strokeWidth="1.2" />
          {k > 1.05 && (
            <rect
              x="166"
              y={topY + 12}
              width="208"
              height={Math.max(12, gap - 24)}
              rx="4"
              fill={`rgba(52,211,153,${Math.min(0.32, (k - 1) * 0.08)})`}
              stroke="#34d399"
              strokeDasharray="4 3"
              strokeWidth="1.2"
            />
          )}
          <rect x="152" y={topY - 6} width="236" height="12" rx="3" fill="#f59e0b" />
          <rect x="152" y={botY - 6} width="236" height="12" rx="3" fill="#60a5fa" />
          {[185, 228, 270, 312, 355].map((x) => (
            <g key={x}>
              <line x1={x} y1={topY + 12} x2={x} y2={botY - 14} stroke="rgba(228,228,231,0.5)" strokeWidth="1.2" />
              <polygon points={`${x},${botY - 10} ${x - 3.5},${botY - 17} ${x + 3.5},${botY - 17}`} fill="#e4e4e7" opacity="0.7" />
            </g>
          ))}
          <text x="270" y="238" textAnchor="middle" fill="#a1a1aa" fontSize="11.5" fontFamily="ui-monospace, monospace">
            d = {d.toFixed(1)} mm · κ = {k.toFixed(1)}
          </text>
        </svg>
      );
    }

    // Clean responsive geometric/analytic visualization for the remaining labs
    const rot = getVal('rot', getVal('angA', getVal('angC', getVal('vol', 30))));
    return (
      <svg viewBox="0 0 540 256" className="h-auto w-full block" aria-label={`Vista previa interactiva de ${curItem.title}`}>
        <rect x="4" y="4" width="532" height="248" rx="7" fill="#050507" stroke="rgba(255,255,255,0.12)" strokeWidth="1.2" />
        <line x1="40" y1="214" x2="500" y2="214" stroke="rgba(255,255,255,0.14)" strokeWidth="1" />
        <line x1="72" y1="26" x2="72" y2="224" stroke="rgba(255,255,255,0.14)" strokeWidth="1" />
        <polygon
          points={`130,206 390,206 ${210 + Math.cos((rot * Math.PI) / 180) * 90},${110 - Math.sin((rot * Math.PI) / 180) * 58}`}
          fill="rgba(96,165,250,0.14)"
          stroke="#60a5fa"
          strokeWidth="2"
        />
        <circle
          cx={210 + Math.cos((rot * Math.PI) / 180) * 90}
          cy={110 - Math.sin((rot * Math.PI) / 180) * 58}
          r="5"
          fill="#34d399"
        />
        <text x="270" y="240" textAnchor="middle" fill="#a1a1aa" fontSize="11.5" fontFamily="ui-monospace, monospace">
          {curItem.short} · {curItem.title}
        </text>
      </svg>
    );
  };

  return (
    <div
      className={`mx-auto w-full bg-black text-zinc-200 ${
        compactFrame ? 'px-2.5 py-2.5' : 'max-w-[1160px] px-4 py-4 sm:px-6'
      }`}
    >
      {/* Fiel a .control-row / .control-top de lab-core.css (0px extra de barra inferior) */}
      <div className="flex flex-wrap items-center gap-1.5 border-b border-white/10 pb-2">
        {/* Grupo compacto unido: [←] + [Labs · Física S14 ▾] */}
        <div ref={switcherRef} className="relative inline-flex items-center shrink-0">
          <div className="inline-flex h-[32px] items-stretch overflow-hidden rounded-[8px] border border-white/14 bg-white/[0.045]">
            <button
              type="button"
              onClick={onBackToCatalog}
              title="Volver al catálogo"
              aria-label="Volver al catálogo"
              className="inline-flex w-[30px] items-center justify-center border-r border-white/12 text-zinc-300 transition-colors hover:bg-blue-400/15 hover:text-white active:bg-blue-400/20"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
            </button>

            <button
              type="button"
              onClick={() => {
                setMenuOpen((o) => !o);
                setMenuQuery('');
              }}
              aria-haspopup="true"
              aria-expanded={menuOpen}
              aria-label="Cambiar de laboratorio"
              className="inline-flex items-center gap-1.5 px-2 text-[12.5px] font-semibold text-zinc-100 whitespace-nowrap transition-colors hover:bg-blue-400/10"
            >
              <svg width="13" height="13" viewBox="0 0 16 16" fill="none" aria-hidden="true" className="shrink-0">
                <rect x="1.5" y="1.5" width="5" height="5" rx="1.2" stroke="#60a5fa" strokeWidth="1.4" />
                <rect x="9.5" y="1.5" width="5" height="5" rx="1.2" stroke="#34d399" strokeWidth="1.4" />
                <rect x="1.5" y="9.5" width="5" height="5" rx="1.2" stroke="#a1a1aa" strokeWidth="1.4" />
                <rect x="9.5" y="9.5" width="5" height="5" rx="1.2" stroke="#a1a1aa" strokeWidth="1.4" />
              </svg>
              <span>Labs · {curItem.short}</span>
              <ChevronDown
                className={`h-3 w-3 text-zinc-400 transition-transform duration-150 ${
                  menuOpen ? 'rotate-180' : ''
                }`}
                aria-hidden="true"
              />
            </button>
          </div>

          {/* Menú desplegable .lab-menu-pop con buscador rápido integrado */}
          {menuOpen && (
            <div
              role="menu"
              className="absolute left-0 top-[38px] z-50 w-[min(340px,calc(100vw-24px))] max-h-[68vh] overflow-y-auto rounded-xl border border-white/15 bg-[#0a0a0d]/95 p-2 shadow-2xl backdrop-blur-md"
            >
              <div className="relative mb-1.5">
                <Search className="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-zinc-500" />
                <input
                  ref={menuSearchRef}
                  type="search"
                  value={menuQuery}
                  onChange={(e) => setMenuQuery(e.target.value)}
                  placeholder="Filtrar labs (S14–S16+)..."
                  className="h-[34px] w-full rounded-lg border border-white/12 bg-white/[0.04] pl-8 pr-7 text-[12.5px] text-white placeholder:text-zinc-500 focus:border-blue-400/60 focus:outline-none"
                />
                {menuQuery && (
                  <button
                    type="button"
                    onClick={() => setMenuQuery('')}
                    aria-label="Limpiar filtro del menú"
                    className="absolute right-1.5 top-1/2 flex h-6 w-6 -translate-y-1/2 items-center justify-center rounded text-zinc-400 hover:text-white"
                  >
                    <X className="h-3.5 w-3.5" />
                  </button>
                )}
              </div>

              {filteredMenuLabs.length === 0 ? (
                <div className="px-2 py-4 text-center text-xs text-zinc-400">
                  Sin coincidencias para &ldquo;{menuQuery}&rdquo;
                </div>
              ) : (
                (['Animados', 'Ejercicios'] as const).map((grp) => {
                  const items = filteredMenuLabs.filter((it) => it.group === grp);
                  if (items.length === 0) return null;
                  return (
                    <div key={grp} className="mb-1">
                      <div className={`px-2 py-1 font-mono-sys text-[10.5px] font-semibold tracking-[0.07em] ${grp === 'Animados' ? 'text-emerald-300' : 'text-amber-300'}`}>
                        {grp === 'Animados' ? 'ANIMADOS · 60 FPS / 3D' : 'EJERCICIOS RESUELTOS'}
                      </div>
                      {items.map((it) => {
                        const isCur = it.file === curItem.file;
                        return (
                          <button
                            key={it.file}
                            type="button"
                            role="menuitem"
                            onClick={() => {
                              onSelectLab(it.file);
                              setMenuOpen(false);
                            }}
                            className={`flex w-full items-center justify-between gap-2 rounded-lg px-2 py-1.5 text-left transition-colors ${
                              isCur
                                ? 'bg-blue-400/15 text-white'
                                : 'text-zinc-300 hover:bg-white/[0.06] hover:text-white'
                            }`}
                          >
                            <span className="min-w-0">
                              <span className="block font-mono-sys text-[10.5px] text-blue-400">
                                {it.short}
                              </span>
                              <span className="block truncate text-[12.5px] font-medium">
                                {it.title}
                              </span>
                            </span>
                            {isCur && (
                              <span className="font-mono-sys text-[10px] text-blue-300 shrink-0">
                                Actual
                              </span>
                            )}
                          </button>
                        );
                      })}
                    </div>
                  );
                })
              )}

              <button
                type="button"
                onClick={() => {
                  setMenuOpen(false);
                  onBackToCatalog();
                }}
                className="mt-1 flex w-full items-center justify-between border-t border-white/10 px-2 pt-2 pb-1 text-[12px] font-medium text-blue-400 hover:text-blue-300"
              >
                <span>Catálogo completo ({LAB_CATALOG.length} labs)</span>
                <span aria-hidden="true">→</span>
              </button>
            </div>
          )}
        </div>

        {/* Botones de modo propios del lab (compactos, single-line) */}
        <div
          className="inline-flex flex-wrap items-center gap-0.5 rounded-[8px] border border-white/10 bg-white/[0.03] p-0.5"
          role="group"
          aria-label="Modos del laboratorio"
        >
          {config.modes.map((label, idx) => {
            const active = activeMode === idx;
            return (
              <button
                key={label}
                type="button"
                onClick={() => setActiveMode(idx)}
                className={`rounded-[6px] px-2 py-1 text-[11.5px] font-medium whitespace-nowrap transition-colors ${
                  active
                    ? 'bg-emerald-400/18 text-emerald-300'
                    : 'text-zinc-400 hover:bg-white/[0.07] hover:text-white'
                }`}
              >
                {label}
              </button>
            );
          })}
        </div>

        <button
          type="button"
          onClick={handleReset}
          className="inline-flex h-[30px] items-center gap-1 rounded-[7px] border border-white/10 bg-white/[0.03] px-2 text-[11.5px] font-medium text-zinc-300 whitespace-nowrap transition-colors hover:bg-white/[0.08] hover:text-white"
        >
          <RotateCcw className="h-3 w-3" aria-hidden="true" />
          <span>Reiniciar</span>
        </button>

        {/* Micro-indicador Offline (solo aparece sin conexión) */}
        {isOffline && (
          <span
            className="inline-flex h-[26px] items-center gap-1 rounded-md border border-amber-400/35 bg-amber-400/10 px-2 font-mono-sys text-[11px] font-medium text-amber-300 whitespace-nowrap"
            role="status"
          >
            <WifiOff className="h-3 w-3" aria-hidden="true" />
            <span>Offline</span>
          </span>
        )}

        <span className="ml-auto font-mono-sys text-[11.5px] text-zinc-400 truncate max-w-full">
          {liveNote}
        </span>
      </div>

      {/* Sliders AMOLED compactos (verificando ajuste en 390×844) */}
      <div
        className={`mt-2 grid gap-1.5 ${
          compactFrame
            ? 'grid-cols-2'
            : 'grid-cols-2 sm:grid-cols-3 lg:grid-cols-5'
        }`}
      >
        {config.sliders.map((s) => {
          const val = getVal(s.id, s.defaultValue);
          const pct = s.max > s.min ? ((val - s.min) / (s.max - s.min)) * 100 : 0;
          return (
            <div
              key={s.id}
              className="rounded-lg border border-white/10 bg-white/[0.025] px-2.5 py-1.5"
            >
              <div className="mb-1 flex items-center justify-between gap-1 text-[11.5px]">
                <span className="font-semibold truncate" style={{ color: s.color }}>
                  {s.label}
                </span>
                <span className="font-mono-sys text-zinc-200 shrink-0">
                  {Number.isInteger(s.step) ? val : val.toFixed(1)}
                  {s.unit ? ` ${s.unit}` : ''}
                </span>
              </div>
              <input
                type="range"
                min={s.min}
                max={s.max}
                step={s.step}
                value={val}
                aria-label={s.label}
                onChange={(e) =>
                  setValues((prev) => ({ ...prev, [s.id]: parseFloat(e.target.value) }))
                }
                className="lab-slider"
                style={
                  {
                    '--c': s.color,
                    '--p': `${pct.toFixed(1)}%`,
                  } as React.CSSProperties
                }
              />
            </div>
          );
        })}
      </div>

      {/* Escenario principal SVG AMOLED */}
      <div className="mt-2 rounded-[10px] border border-white/10 bg-white/[0.02] p-2">
        <div className="mb-1.5 flex items-center justify-between gap-2 px-1">
          <span className="font-mono-sys text-[11px] font-semibold tracking-[0.04em] text-zinc-400 truncate">
            {config.stageTitle}
          </span>
          <a
            href={`/live/${curItem.file}`}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 font-mono-sys text-[11px] text-blue-400 hover:text-blue-300 whitespace-nowrap shrink-0"
          >
            <span>Lab real</span>
            <ExternalLink className="h-3 w-3" aria-hidden="true" />
          </a>
        </div>
        {renderStageSVG()}
      </div>
    </div>
  );
};
