#!/usr/bin/env bash
set -euo pipefail
git init -q -b main
mkdir -p app/products
cat > package.json <<'J'
{ "name": "storefront", "private": true,
  "scripts": { "build": "next build", "start": "next start" },
  "dependencies": { "next": "15.1.0", "react": "19.0.0", "react-dom": "19.0.0" } }
J
echo '{ "name": "storefront", "lockfileVersion": 3, "packages": {} }' > package-lock.json
cat > app/layout.tsx <<'TSX'
export default function Root({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
TSX
cat > app/page.tsx <<'TSX'
export default function Home() { return <main><h1>Shop</h1><a href="/products">Products</a></main>; }
TSX
cat > app/products/page.tsx <<'TSX'
export default async function Products() {
  const res = await fetch(`${process.env.API_URL}/products`, { cache: "no-store" });
  const items: { id: number; name: string }[] = await res.json();
  return <ul>{items.map((p) => <li key={p.id}>{p.name}</li>)}</ul>;
}
TSX
mkdir -p app/api/health
cat > app/api/health/route.ts <<'TS'
export function GET() { return Response.json({ ok: true }); }
TS
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "init"
