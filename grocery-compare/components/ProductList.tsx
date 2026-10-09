'use client';

import { EnrichedProduct } from '@/lib/types';
import Image from 'next/image';

interface ProductListProps {
  products: EnrichedProduct[];
}

export default function ProductList({ products }: ProductListProps) {
  if (products.length === 0) {
    return (
      <div className="text-center text-gray-500 mt-10 p-8 bg-white rounded-xl shadow-sm">
        <p className="text-lg">No products found.</p>
        <p className="text-sm mt-2">Try searching for generic terms like <span className="font-semibold">&quot;butter&quot;</span>, <span className="font-semibold">&quot;milk&quot;</span>, or <span className="font-semibold">&quot;coke&quot;</span>.</p>
      </div>
    );
  }

  // Group products by weight and approximate name to show comparisons
  const groupedProducts: Record<string, EnrichedProduct[]> = {};

  products.forEach((product) => {
    // simple grouping key: first word of name + weight
    const key = `${product.name.split(' ')[0]}-${product.weight}`;
    if (!groupedProducts[key]) {
      groupedProducts[key] = [];
    }
    groupedProducts[key].push(product);
  });

  return (
    <div className="w-full max-w-5xl mx-auto space-y-12">
      {Object.entries(groupedProducts).map(([key, group]) => {
        // Calculate group statistics
        const minPrice = Math.min(...group.map(p => p.price));
        const maxPrice = Math.max(...group.map(p => p.price));
        const bestDealProduct = group.find(p => p.price === minPrice);
        const maxSavings = maxPrice - minPrice;
        const maxSavingsPercent = maxPrice > 0 ? Math.round((maxSavings / maxPrice) * 100) : 0;

        // Only show comparison if we have more than 1 store, otherwise just list
        const isComparison = group.length > 1;

        return (
          <div key={key} className="bg-white rounded-2xl shadow-lg border border-gray-100 overflow-hidden">
            {/* Header / Summary Section */}
            <div className="bg-gray-50 p-6 border-b border-gray-100 flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <h3 className="text-2xl font-bold text-gray-800 capitalize">
                  {group[0].name.split(' ').slice(0, 3).join(' ')} <span className="text-gray-500 font-medium text-lg">({group[0].weight})</span>
                </h3>
                <p className="text-gray-500 text-sm mt-1">
                  Found in {group.length} store{group.length !== 1 ? 's' : ''}
                </p>
              </div>

              {isComparison && bestDealProduct && (
                <div className="flex items-center gap-4 bg-green-50 px-4 py-3 rounded-xl border border-green-100">
                  <div className="text-green-600">
                    <span className="block text-xs font-bold uppercase tracking-wider">Best Deal</span>
                    <span className="block font-bold text-lg">{bestDealProduct.store}</span>
                  </div>
                  <div className="h-8 w-px bg-green-200"></div>
                  <div>
                     <span className="block text-xs text-gray-500">Save up to</span>
                     <span className="block font-bold text-green-700">₹{maxSavings} ({maxSavingsPercent}%)</span>
                  </div>
                </div>
              )}
            </div>

            {/* Product Grid */}
            <div className="p-6">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                {group.map((product) => {
                  const isBestDeal = product.price === minPrice && isComparison;

                  return (
                    <div
                      key={product.id}
                      className={`relative flex flex-col p-5 rounded-xl border-2 transition-all duration-300 ${
                        isBestDeal
                          ? 'border-green-500 bg-white shadow-xl scale-105 z-10 ring-4 ring-green-50'
                          : 'border-gray-100 hover:border-gray-300 hover:shadow-md bg-white'
                      }`}
                    >
                      {isBestDeal && (
                        <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-4 py-1 bg-green-600 text-white text-xs font-bold rounded-full shadow-sm uppercase tracking-wide whitespace-nowrap">
                          Lowest Price
                        </div>
                      )}

                      <div className="relative w-full h-40 mb-4 bg-gray-50 rounded-lg p-2">
                        <Image
                          src={product.imageUrl}
                          alt={product.name}
                          fill
                          className="object-contain mix-blend-multiply"
                        />
                      </div>

                      <div className="flex-1 flex flex-col">
                        <div className="flex items-center justify-between mb-2">
                           <span className={`text-xs font-bold px-2 py-1 rounded uppercase ${
                             product.store === 'Blinkit' ? 'bg-yellow-100 text-yellow-800' :
                             product.store === 'Zepto' ? 'bg-purple-100 text-purple-800' :
                             'bg-orange-100 text-orange-800'
                           }`}>
                             {product.store}
                           </span>
                           {product.discount && (
                             <span className="text-xs font-semibold text-red-600 bg-red-50 px-2 py-1 rounded">
                               {product.discount}
                             </span>
                           )}
                        </div>

                        <h4 className="text-base font-medium text-gray-800 line-clamp-2 mb-3 min-h-[3rem]" title={product.name}>
                          {product.name}
                        </h4>

                        <div className="mt-auto">
                          <div className="flex items-baseline gap-2 mb-4">
                            <span className="text-2xl font-bold text-gray-900">₹{product.price}</span>
                            {product.originalPrice && product.originalPrice > product.price && (
                              <span className="text-sm text-gray-400 line-through">₹{product.originalPrice}</span>
                            )}
                          </div>

                          <a
                            href={product.link}
                            target="_blank"
                            rel="noopener noreferrer"
                            className={`block w-full py-3 text-sm font-bold rounded-lg text-center transition-all ${
                              isBestDeal
                                ? 'bg-green-600 text-white hover:bg-green-700 shadow-lg shadow-green-200'
                                : 'bg-gray-100 text-gray-700 hover:bg-gray-200 hover:text-gray-900'
                            }`}
                          >
                            Buy on {product.store}
                          </a>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
