export type Product = { id: string; name: string; priceSatang: number };

const products: Product[] = [
  { id: "p1", name: "Mango", priceSatang: 4500 },
  { id: "p2", name: "Durian", priceSatang: 32000 },
];

export function findProduct(id: string): Product | undefined {
  return products.find((p) => p.id === id);
}

// member discount, exported through index.ts (ADR-0002)
export const memberDiscountPercent = 5;
