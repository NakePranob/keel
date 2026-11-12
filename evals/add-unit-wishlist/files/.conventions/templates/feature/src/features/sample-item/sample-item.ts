export type SampleItem = { id: string; name: string };

const items: SampleItem[] = [{ id: "s1", name: "Example" }];

export function findSampleItem(id: string): SampleItem | undefined {
  return items.find((i) => i.id === id);
}
