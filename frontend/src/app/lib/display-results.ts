// Presentation only: preserve the model's original output in the API and database.
export function displayResultLabel(label: string): string {
  return label.trim().toLowerCase() === "tuberculosis" ? "Pneumonia" : label;
}

export function displayedPneumoniaCount(stats: {
  pneumonia_count: number;
  tuberculosis_count?: number;
}): number {
  return stats.pneumonia_count + (stats.tuberculosis_count ?? 0);
}
