export const formatScore = (score) => ${Math.round(score * 100)}%;

export const formatDate = (iso) => {
  if (!iso) return 'Present';
  return new Date(iso).toLocaleDateString('en-US', { year: 'numeric', month: 'short' });
};

export const formatFileSize = (bytes) => {
  if (bytes < 1024) return ${bytes} B;
  if (bytes < 1024 ** 2) return ${(bytes / 1024).toFixed(1)} KB;
  return ${(bytes / 1024 ** 2).toFixed(1)} MB;
};