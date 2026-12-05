import type { Dataset, Entry } from './domain';
const products = [
  ['Home & living', 'Ceramic dinner set', 2400], ['Home & living', 'Cotton throw', 1600],
  ['Electronics', 'Wireless speaker', 3200], ['Electronics', 'Desk lamp', 1800],
  ['Apparel', 'Everyday shirt', 1400], ['Apparel', 'Canvas tote', 700],
  ['Personal care', 'Skincare essentials', 1200], ['Personal care', 'Bath collection', 900],
] as const;
export function makeDemo(): Dataset {
  const entries: Entry[] = [];
  for (const year of [2024, 2025]) for (let month = 1; month <= 12; month++) {
    const date = `${year}-${String(month).padStart(2, '0')}-15`;
    products.forEach(([category, product, price], i) => {
      const season = [0.88, 0.84, 0.96, 0.92, 1, 0.95, 1.04, 1.02, 1.12, 1.18, 1.36, 1.46][month - 1];
      const quantity = Math.round((90 + (i % 3) * 35) * season * (year === 2025 ? 1.12 : 1));
      const revenue = quantity * price * 100;
      const costRate = year === 2025 ? (category === 'Electronics' ? 0.81 : 0.65) : (category === 'Electronics' ? 0.69 : 0.60);
      entries.push({ id: `s-${year}-${month}-${i}`, date, kind: 'sale', category, product, quantity, revenue, cogs: Math.round(revenue * costRate), expense: 0, cost_behavior: '' });
    });
    const add = (category: string, amount: number, behavior: 'fixed' | 'variable') => entries.push({ id: `e-${year}-${month}-${category}`, date, kind: 'expense', category, product: '', quantity: 0, revenue: 0, cogs: 0, expense: Math.round(amount * 100), cost_behavior: behavior });
    add('Rent & utilities', year === 2025 ? 92000 : 85000, 'fixed');
    add('Team & administration', year === 2025 ? 110000 : 100000, 'fixed');
    add('Logistics', (year === 2025 ? 44000 : 33000) * (1 + month / 30), 'variable');
    add('Marketing', (year === 2025 ? 35000 : 28000) * (1 + month / 40), 'variable');
  }
  return { id: 'demo-retail-v1', name: 'Meridian Retail', synthetic: true, currency: 'INR', entries, expensesComplete: true };
}
