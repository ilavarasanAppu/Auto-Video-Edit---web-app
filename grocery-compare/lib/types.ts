export interface Product {
  id: string;
  name: string;
  price: number;
  originalPrice?: number;
  weight: string;
  store: 'Blinkit' | 'Zepto' | 'Instamart';
  imageUrl: string;
  link: string;
  discount?: string;
}

export interface EnrichedProduct extends Product {
  savingsAmount: number;
  savingsPercentage: number;
}
