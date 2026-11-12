import { findProduct } from "../catalog/index.ts";
import { memberDiscountPercent } from "../catalog/products.ts";

export type Line = { productId: string; qty: number };

export function totalSatang(lines: Line[], member: boolean): number {
  const sum = lines.reduce((acc, l) => acc + (findProduct(l.productId)?.priceSatang ?? 0) * l.qty, 0);
  return member ? Math.round(sum * (100 - memberDiscountPercent) / 100) : sum;
}
