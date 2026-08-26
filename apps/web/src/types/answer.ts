export interface BBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface AnswerRegion {
  page: number;
  bbox: BBox;
}

export interface Answer {
  id: string;
  detected_label: string | null;
  text: string;
  regions: AnswerRegion[];
  confidence: number;
}