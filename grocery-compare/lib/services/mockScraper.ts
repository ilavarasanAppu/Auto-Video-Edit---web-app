import { Product } from '@/lib/types';

const MOCK_DB: Product[] = [
  // Amul Butter
  {
    id: 'b-butter-500',
    name: 'Amul Pasteurised Butter',
    price: 275,
    originalPrice: 285,
    weight: '500 g',
    store: 'Blinkit',
    imageUrl: 'https://cdn.grofers.com/cdn-cgi/image/f=auto,fit=scale-down,q=85,metadata=none,w=480,h=480/app/images/products/sliding_image/160a.jpg',
    link: 'https://blinkit.com/prn/amul-pasteurised-butter/prid/160',
    discount: '4% OFF'
  },
  {
    id: 'z-butter-500',
    name: 'Amul Salted Butter',
    price: 280,
    originalPrice: 285,
    weight: '500 g',
    store: 'Zepto',
    imageUrl: 'https://cdn.grofers.com/cdn-cgi/image/f=auto,fit=scale-down,q=85,metadata=none,w=480,h=480/app/images/products/sliding_image/160a.jpg',
    link: 'https://zeptonow.com',
    discount: '2% OFF'
  },
  {
    id: 'i-butter-500',
    name: 'Amul Butter - Pasteurised',
    price: 269,
    originalPrice: 285,
    weight: '500 g',
    store: 'Instamart',
    imageUrl: 'https://instamart-media-assets.swiggy.com/swiggy/image/upload/fl_lossy,f_auto,q_auto,h_600/RX_THUMBNAIL/IMAGES/VENDOR/2024/6/13/b5b5b5b5-b5b5-4b5b-b5b5-b5b5b5b5b5b5_12345.jpg', // Placeholder-ish
    link: 'https://www.swiggy.com/instamart',
    discount: '6% OFF'
  },

  // Amul Butter 100g
  {
    id: 'b-butter-100',
    name: 'Amul Pasteurised Butter',
    price: 56,
    originalPrice: 58,
    weight: '100 g',
    store: 'Blinkit',
    imageUrl: 'https://cdn.grofers.com/cdn-cgi/image/f=auto,fit=scale-down,q=85,metadata=none,w=480,h=480/app/images/products/sliding_image/160a.jpg',
    link: 'https://blinkit.com',
    discount: '3% OFF'
  },
  {
    id: 'z-butter-100',
    name: 'Amul Salted Butter',
    price: 58,
    weight: '100 g',
    store: 'Zepto',
    imageUrl: 'https://cdn.grofers.com/cdn-cgi/image/f=auto,fit=scale-down,q=85,metadata=none,w=480,h=480/app/images/products/sliding_image/160a.jpg',
    link: 'https://zeptonow.com',
  },

  // Milk
  {
    id: 'b-milk-500',
    name: 'Amul Gold Full Cream Fresh Milk',
    price: 33,
    weight: '500 ml',
    store: 'Blinkit',
    imageUrl: 'https://cdn.grofers.com/cdn-cgi/image/f=auto,fit=scale-down,q=85,metadata=none,w=480,h=480/app/images/products/sliding_image/19512a.jpg',
    link: 'https://blinkit.com'
  },
  {
    id: 'z-milk-500',
    name: 'Amul Gold Full Cream Milk',
    price: 34,
    weight: '500 ml',
    store: 'Zepto',
    imageUrl: 'https://cdn.grofers.com/cdn-cgi/image/f=auto,fit=scale-down,q=85,metadata=none,w=480,h=480/app/images/products/sliding_image/19512a.jpg',
    link: 'https://zeptonow.com'
  },
  {
    id: 'i-milk-500',
    name: 'Amul Gold Milk',
    price: 33,
    weight: '500 ml',
    store: 'Instamart',
    imageUrl: 'https://instamart-media-assets.swiggy.com/swiggy/image/upload/fl_lossy,f_auto,q_auto,h_600/RX_THUMBNAIL/IMAGES/VENDOR/2024/6/13/milk.jpg',
    link: 'https://instamart.swiggy.com'
  },

  // Coke
  {
    id: 'b-coke-750',
    name: 'Coca-Cola Soft Drink',
    price: 40,
    originalPrice: 45,
    weight: '750 ml',
    store: 'Blinkit',
    imageUrl: 'https://cdn.grofers.com/cdn-cgi/image/f=auto,fit=scale-down,q=85,metadata=none,w=480,h=480/app/images/products/sliding_image/160a.jpg',
    link: 'https://blinkit.com',
    discount: '11% OFF'
  },
  {
    id: 'z-coke-750',
    name: 'Coca-Cola',
    price: 42,
    originalPrice: 45,
    weight: '750 ml',
    store: 'Zepto',
    imageUrl: 'https://cdn.grofers.com/cdn-cgi/image/f=auto,fit=scale-down,q=85,metadata=none,w=480,h=480/app/images/products/sliding_image/160a.jpg',
    link: 'https://zeptonow.com',
    discount: '6% OFF'
  },

  // Onion
  {
    id: 'b-onion-1kg',
    name: 'Onion',
    price: 65,
    originalPrice: 80,
    weight: '1 kg',
    store: 'Blinkit',
    imageUrl: 'https://cdn.grofers.com/cdn-cgi/image/f=auto,fit=scale-down,q=85,metadata=none,w=480,h=480/app/images/products/sliding_image/160a.jpg',
    link: 'https://blinkit.com',
    discount: '19% OFF'
  },
  {
    id: 'z-onion-1kg',
    name: 'Onion',
    price: 59,
    originalPrice: 70,
    weight: '1 kg',
    store: 'Zepto',
    imageUrl: 'https://cdn.grofers.com/cdn-cgi/image/f=auto,fit=scale-down,q=85,metadata=none,w=480,h=480/app/images/products/sliding_image/160a.jpg',
    link: 'https://zeptonow.com',
    discount: '15% OFF'
  },
  {
    id: 'i-onion-1kg',
    name: 'Fresh Onion',
    price: 62,
    weight: '1 kg',
    store: 'Instamart',
    imageUrl: 'https://instamart-media-assets.swiggy.com/swiggy/image/upload/fl_lossy,f_auto,q_auto,h_600/RX_THUMBNAIL/IMAGES/VENDOR/2024/6/13/onion.jpg',
    link: 'https://instamart.swiggy.com'
  }
];

export async function searchProducts(query: string): Promise<Product[]> {
  // Simulate network delay
  await new Promise(resolve => setTimeout(resolve, 800));

  if (!query) return [];

  const lowerQuery = query.toLowerCase();

  return MOCK_DB.filter(product =>
    product.name.toLowerCase().includes(lowerQuery) ||
    product.weight.toLowerCase().includes(lowerQuery)
  );
}
