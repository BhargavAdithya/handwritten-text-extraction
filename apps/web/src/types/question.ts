export interface Question {
  id: string;
  number: string;
  subpart: string | null;
  display_label: string;
  text: string;
  order: number;
  page: number | null;
}