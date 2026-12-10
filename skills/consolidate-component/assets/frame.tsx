import type { ReactNode } from 'react';

// Scratch only, never committed. Frames one PR's before/after rows so a
// headless screenshot of the page is the whole picture. Assumes React and
// Tailwind. Every animation is paused, so a capture always shows the same
// pose. A library that animates with its own keyframes may need one more
// selector in the className below. The style tag hides framework dev
// overlays; add the ones your stack shows.
export function Shot({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <div
      id="shot"
      className="fixed inset-0 z-[2147483647] overflow-auto bg-white p-8 font-sans text-gray-900 [&_*]:![animation-play-state:paused]"
    >
      <style>{'nextjs-portal,[class*="tsqd"]{display:none!important}'}</style>
      <h1 className="mb-1 text-xl font-semibold">{title}</h1>
      <div className="mb-4 grid grid-cols-[220px_1fr_1fr] gap-x-6 border-b border-gray-300 pb-2 text-sm font-semibold text-gray-500 uppercase">
        <span>Where</span>
        <span>Before</span>
        <span>After</span>
      </div>
      <div className="flex flex-col gap-3">{children}</div>
    </div>
  );
}

// One row: a label, the old markup, the new markup. `bg` is a Tailwind class
// for the cell background, e.g. the card color the element sits on.
export function Row({
  label,
  note,
  bg = 'bg-white',
  before,
  after,
}: {
  label: string;
  note?: string;
  bg?: string;
  before: ReactNode;
  after: ReactNode;
}) {
  const cell = `flex min-h-16 items-center justify-center rounded-md border border-gray-200 p-3 ${bg}`;
  return (
    <div className="grid grid-cols-[220px_1fr_1fr] items-center gap-x-6">
      <div className="text-sm">
        <div className="font-medium">{label}</div>
        {note ? <div className="text-xs text-gray-500">{note}</div> : null}
      </div>
      <div className={cell}>{before}</div>
      <div className={cell}>{after}</div>
    </div>
  );
}
