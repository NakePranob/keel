export type OrderStatus = "placed" | "shipped";
export type Order = { id: number; customer: string; status: OrderStatus; placedAt: string };

const orders = new Map<number, Order>();
let nextId = 1;

export function placeOrder(customer: string): Order {
  const o: Order = { id: nextId++, customer, status: "placed", placedAt: new Date().toISOString() };
  orders.set(o.id, o);
  return o;
}

export function markShipped(id: number): Order {
  const o = orders.get(id);
  if (!o) throw new Error(`order ${id} not found`);
  o.status = "shipped";
  return o;
}

export function listOrders(customer: string): Order[] {
  return [...orders.values()].filter((o) => o.customer === customer);
}

export function getOrder(id: number): Order | undefined {
  return orders.get(id);
}
