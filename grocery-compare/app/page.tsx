'use client';

import { useState } from 'react';
import Search from '@/components/Search';
import ProductList from '@/components/ProductList';
import { EnrichedProduct } from '@/lib/types';

export default function Home() {
  const [results, setResults] = useState<EnrichedProduct[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSearch = async (query: string) => {
    setIsLoading(true);
    setHasSearched(true);
    setError(null);
    try {
      const res = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
      if (!res.ok) throw new Error('Failed to fetch data. Please try again.');
      const data = await res.json();
      setResults(data.results || []);
    } catch (err) {
      console.error(err);
      setError('Something went wrong. Please try again later.');
      setResults([]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main className="flex min-h-screen flex-col items-center p-4 md:p-8 bg-gray-50 text-gray-900 font-sans">
      <header className="w-full max-w-5xl flex flex-col md:flex-row items-center justify-between mb-8 md:mb-16 gap-4">
        <div className="flex items-center gap-3">
           <div className="bg-green-600 text-white p-2 rounded-lg">
             <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
               <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z" />
             </svg>
           </div>
           <span className="text-2xl md:text-3xl font-extrabold text-gray-800 tracking-tight">Grocery<span className="text-green-600">Compare</span></span>
        </div>

        <nav className="flex gap-4 md:gap-6 text-sm md:text-base font-medium text-gray-600">
           <a href="#" className="hover:text-green-600 transition-colors">How it Works</a>
           <a href="#" className="hover:text-green-600 transition-colors">Popular items</a>
           <a href="#" className="hover:text-green-600 transition-colors">About</a>
        </nav>
      </header>

      <section className="w-full max-w-3xl text-center mb-12">
        <h1 className="text-3xl md:text-5xl font-extrabold mb-6 text-gray-900 tracking-tight leading-tight">
          Compare Grocery Prices Across <br className="hidden md:block" />
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-green-600 to-teal-500">Blinkit, Zepto & Instamart</span>
        </h1>
        <p className="text-base md:text-lg text-gray-600 mb-8 max-w-xl mx-auto leading-relaxed">
          Stop switching apps. Search once, see all prices, and save money on every order instantly.
        </p>

        <Search onSearch={handleSearch} isLoading={isLoading} />
      </section>

      {isLoading ? (
        <div className="w-full max-w-4xl flex justify-center py-20">
          <div className="flex flex-col items-center gap-4">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600"></div>
            <p className="text-gray-500 animate-pulse">Finding the best deals...</p>
          </div>
        </div>
      ) : hasSearched ? (
        <section className="w-full max-w-6xl animate-in fade-in slide-in-from-bottom-4 duration-500 pb-20">
           {error ? (
             <div className="text-center p-8 bg-red-50 text-red-600 rounded-xl border border-red-100 max-w-lg mx-auto">
               <p className="font-bold">{error}</p>
             </div>
           ) : (
             <ProductList products={results} />
           )}
        </section>
      ) : (
        <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-6 text-center max-w-5xl w-full px-4">
           <div className="p-8 bg-white rounded-2xl shadow-sm border border-gray-100 hover:shadow-lg transition-all hover:-translate-y-1 duration-300">
              <div className="text-5xl mb-6">🔍</div>
              <h3 className="text-xl font-bold mb-3 text-gray-800">One Search</h3>
              <p className="text-gray-500 leading-relaxed">Type any grocery item and instantly see results from all major quick-commerce apps.</p>
           </div>
           <div className="p-8 bg-white rounded-2xl shadow-sm border border-gray-100 hover:shadow-lg transition-all hover:-translate-y-1 duration-300">
              <div className="text-5xl mb-6">📊</div>
              <h3 className="text-xl font-bold mb-3 text-gray-800">Compare Live</h3>
              <p className="text-gray-500 leading-relaxed">View prices side-by-side. We normalize weights and quantities for fair comparison.</p>
           </div>
           <div className="p-8 bg-white rounded-2xl shadow-sm border border-gray-100 hover:shadow-lg transition-all hover:-translate-y-1 duration-300">
              <div className="text-5xl mb-6">🏆</div>
              <h3 className="text-xl font-bold mb-3 text-gray-800">Save Big</h3>
              <p className="text-gray-500 leading-relaxed">We automatically highlight the lowest price and calculate your savings.</p>
           </div>
        </div>
      )}

      <footer className="w-full py-8 mt-auto border-t border-gray-200 text-center text-gray-400 text-sm">
        <p>&copy; 2024 GroceryCompare. Not affiliated with Blinkit, Zepto, or Swiggy.</p>
      </footer>
    </main>
  );
}
