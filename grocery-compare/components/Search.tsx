'use client';

import { useState } from 'react';

interface SearchProps {
  onSearch: (query: string) => void;
  isLoading: boolean;
}

export default function Search({ onSearch, isLoading }: SearchProps) {
  const [query, setQuery] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      onSearch(query);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="w-full max-w-2xl mx-auto mb-8">
      <div className="relative flex items-center">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search for groceries (e.g., 'butter', 'milk')..."
          className="w-full px-5 py-3 text-lg border-2 border-green-500 rounded-full focus:outline-none focus:ring-2 focus:ring-green-300 shadow-md text-gray-800"
          disabled={isLoading}
        />
        <button
          type="submit"
          className="absolute right-2 top-1.5 bottom-1.5 px-6 bg-green-600 text-white rounded-full hover:bg-green-700 transition-colors disabled:bg-green-400"
          disabled={isLoading || !query.trim()}
        >
          {isLoading ? 'Searching...' : 'Search'}
        </button>
      </div>
    </form>
  );
}
