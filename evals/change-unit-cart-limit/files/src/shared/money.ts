// Money is integer satang everywhere; format only at the edge.
export function formatBaht(satang: number): string {
  return (satang / 100).toLocaleString("th-TH", { style: "currency", currency: "THB" });
}
