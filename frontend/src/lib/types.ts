export interface ProductInfo {
  product_name: string;
  product_family: string;
  url: string;
  visible_starting_price: string | null;
  visible_configuration_options: string[];
  notes: string[];
}

export interface ExtractedPage {
  url: string;
  page_type: string;
  page_title: string | null;
  source_summary: string | null;
  products: ProductInfo[];
  missing_fields: string[];
}

export interface AskResponse {
  question: string;
  answer: string;
  extracted_data: ExtractedPage[];
  source_urls: string[];
  notes: string[];
}

