# CBM Design System & Presentation Patterns Reference

Extracted directly from `CBM_Template_Final 2.pptx` (official Barbosa Mello presentation and visual identity manual).

## 1. Official Color Palette & Semantics

### Primary Brand Colors
- **Azul Marinho**: `#152663` — Main authority, dark headers, dark section dividers, sidebars, primary contrast.
- **Azul Royal**: `#1D4F91` — Primary CBM brand color, primary CTA buttons, active state, accent borders, primary badges.
- **Preto Institucional**: `#1D1D1B` — Primary body typography on light backgrounds, high contrast.
- **Branco Puro**: `#FFFFFF` — Card backgrounds, surfaces, light slide canvases.

### Accent & Secondary Colors
- **Verde Institucional**: `#089967` — Success state, validated assets, positive KPI metrics.
- **Azul Turquesa**: `#449EA3` — Secondary metrics, complementary data visuals, neutral technical tags.
- **Laranja CBM**: `#F56733` — Attention badges, alert callouts, highlighted metrics, secondary actions.
- **Roxo Primário**: `#7030A0` — Special categories, milestone dividers, executive highlights.

### Operational Status & Restriction Semaphore (Slide 02)
- **Restrição Aberta**: `#C00000` (Red)
- **Em Andamento / Futura**: `#00B0F0` (Cyan Blue)
- **Resolvida / Concluído**: `#00B050` (Green)
- **Neutro / Inativo**: `#7F7F7F` (Gray)
- **Divisores & Bordas**: `#D9D9D9` / `#E7E6E6` (Light Gray)

## 2. Typography Scale (Segoe UI)

- **Slide Hero / Capa**: `40pt a 66pt` (Segoe UI Bold / Semibold)
- **Subtítulo de Capa**: `18pt a 32pt` (Segoe UI Regular / Light / Uppercase)
- **Título de Seção / Divisor**: `28pt a 44pt` (Segoe UI Bold / Semibold)
- **Título de Página / Header**: `28pt a 40pt` (Segoe UI Light / Bold)
- **Callout / Frase de Destaque**: `28pt a 48pt`
- **Big Number (KPI Display)**: `40pt a 72pt` (Segoe UI Light / Bold)
- **Título do Indicador (Label)**: `14pt` (Segoe UI Bold / CAIXA ALTA)
- **Descritivo do Indicador**: `11pt a 14pt` (Segoe UI Regular)
- **Alternativas a Bullets (Ícones / Números)**: `16pt a 24pt`
- **Fluxo de Etapas (Passo a Passo)**: `14pt a 20pt` (Números 01-04 em destaque)
- **Linha do Tempo / Timelines**: `12pt a 16pt`
- **Títulos de Cards / Tabelas**: `14pt` (Segoe UI Bold)
- **Texto Corrido Padrão**: `12pt a 16pt`
- **Detalhes Técnicos / Rodapés**: `10pt a 12pt`

## 3. UI Component Patterns

### KPI Widget (4 Columns)
- Container: `bg-white border border-[#D9D9D9] p-5 rounded-lg shadow-sm`
- Number: `text-4xl font-light text-[#1D4F91]` (or green/orange depending on threshold)
- Label: `text-sm font-bold uppercase tracking-wider text-[#1D1D1B] mt-2`
- Description: `text-xs text-[#7F7F7F] mt-1 line-clamp-2`

### Data Tables
- Header: `bg-[#152663] text-white font-bold text-sm px-4 py-3`
- Rows: `hover:bg-[#F8F9FA] border-b border-[#D9D9D9] text-sm text-[#1D1D1B]`
- Status Badges:
  - Aberta: `bg-red-50 text-[#C00000] border border-[#C00000]/30 font-bold px-2 py-0.5 rounded-full text-xs`
  - Em Andamento: `bg-sky-50 text-[#00B0F0] border border-[#00B0F0]/30 font-bold px-2 py-0.5 rounded-full text-xs`
  - Concluído: `bg-emerald-50 text-[#00B050] border border-[#00B050]/30 font-bold px-2 py-0.5 rounded-full text-xs`

### Process Steps (01 to 04)
- Step Number Circle: `w-10 h-10 rounded-full bg-[#1D4F91] text-white flex items-center justify-center font-black text-base`
- Step Title: `font-bold text-[#1D1D1B] text-base`
- Step Text: `text-sm text-[#3F3F3F]`
