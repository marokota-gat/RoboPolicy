const itDateFmt = new Intl.DateTimeFormat("it-IT", { dateStyle: "short" });
const itDateTimeFmt = new Intl.DateTimeFormat("it-IT", { dateStyle: "short", timeStyle: "short" });
const euroFmt = new Intl.NumberFormat("it-IT", { style: "currency", currency: "EUR" });
const pctFmt = new Intl.NumberFormat("it-IT", { style: "percent", maximumFractionDigits: 1 });

export const fmtDate = (iso: string) => itDateFmt.format(new Date(iso));
export const fmtDateTime = (iso: string) => itDateTimeFmt.format(new Date(iso));
export const fmtEuro = (euro: number) => euroFmt.format(euro);
export const fmtCentesimi = (centesimi: number) => euroFmt.format(centesimi / 100);
export const fmtPercent = (ratio: number) => pctFmt.format(ratio);
export const fmtWh = (wh: number) => `${wh.toFixed(2)} Wh`;
export const fmtDurata = (tsInizio: string, tsFine: string) => {
  const diffMs = new Date(tsFine).getTime() - new Date(tsInizio).getTime();
  const mins = Math.floor(diffMs / 60000);
  const secs = Math.floor((diffMs % 60000) / 1000);
  return `${mins}m ${secs}s`;
};
