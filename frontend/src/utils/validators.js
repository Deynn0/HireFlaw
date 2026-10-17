export const isValidEmail = (email) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);

export const isValidResumeFile = (file) => {
  if (!file) return false;
  const allowed = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain'];
  return allowed.includes(file.type) && file.size <= 25 * 1024 * 1024;
};

/**
 * Validates whether a job ID is a non-empty, valid UUID or safe identifier.
 * Prevents invalid job ID calls like /parse/undefined, /parse/null, or malformed strings.
 */
export const isValidJobId = (jobId) => {
  if (jobId === null || jobId === undefined) return false;
  if (typeof jobId !== 'string' && typeof jobId !== 'number') return false;

  const str = String(jobId).trim();
  if (!str) return false;

  // Reject literal JS string representations of null/undefined
  const lower = str.toLowerCase();
  if (lower === 'undefined' || lower === 'null' || lower === '[object object]' || lower === 'nan') {
    return false;
  }

  // Length check: standard UUID is 36 chars; safe identifiers 8-128
  if (str.length < 8 || str.length > 128) return false;

  // Standard RFC-4122 UUID format (case-insensitive)
  const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
  // Permissive alphanumeric hyphenated identifier (for mocks or custom backend keys)
  const safeIdRegex = /^[a-zA-Z0-9_-]{8,64}$/;

  return uuidRegex.test(str) || safeIdRegex.test(str);
};