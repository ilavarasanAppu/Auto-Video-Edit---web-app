import { NextResponse } from 'next/server';
import { searchProducts } from '@/lib/services/mockScraper';
import { EnrichedProduct } from '@/lib/types';

export async function GET(request: Request) {
  const { searchParams } = new URL(request.url);
  const query = searchParams.get('q');

  if (!query) {
    return NextResponse.json({ error: 'Query parameter "q" is required' }, { status: 400 });
  }

  try {
    const products = await searchProducts(query);

    // Enrich the products with calculated savings
    const enrichedProducts: EnrichedProduct[] = products.map((product) => {
      const originalPrice = product.originalPrice || product.price;
      const savingsAmount = originalPrice - product.price;
      const savingsPercentage = originalPrice > 0 ? Math.round((savingsAmount / originalPrice) * 100) : 0;

      return {
        ...product,
        savingsAmount,
        savingsPercentage,
      };
    });

    // Simple grouping logic (optional, for frontend use later)
    // We could group by 'weight' and normalized 'name' here if needed.
    // For now, returning flat list sorted by price (ascending) as default useful sort.
    enrichedProducts.sort((a, b) => a.price - b.price);

    return NextResponse.json({ results: enrichedProducts });
  } catch (error) {
    console.error('Search error:', error);
    return NextResponse.json({ error: 'Internal Server Error' }, { status: 500 });
  }
}
