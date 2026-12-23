const apiKey = import.meta.env.VITE_FIREBASE_API_KEY?.trim() || "";
const projectId = import.meta.env.VITE_FIREBASE_PROJECT_ID?.trim() || "";
const documentsUrl = `https://firestore.googleapis.com/v1/projects/${encodeURIComponent(projectId)}/databases/(default)/documents`;

export const reviewsConfigured = Boolean(apiKey && projectId);

function assertConfigured() {
  if (!reviewsConfigured) throw new Error("Firebase reviews are not configured.");
}

function readField(fields, name, type) {
  const value = fields[name]?.[type];
  if (value === undefined) throw new Error("The reviews service returned an invalid review.");
  return value;
}

export async function fetchApprovedReviews() {
  assertConfigured();

  const response = await fetch(
    `${documentsUrl}:runQuery?key=${encodeURIComponent(apiKey)}`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        structuredQuery: {
          from: [{ collectionId: "testimonials" }],
          where: {
            fieldFilter: {
              field: { fieldPath: "status" },
              op: "EQUAL",
              value: { stringValue: "approved" },
            },
          },
          orderBy: [{ field: { fieldPath: "createdAt" }, direction: "DESCENDING" }],
          limit: 50,
        },
      }),
    },
  );
  if (!response.ok) {
    throw new Error(`Loading approved reviews failed with status ${response.status}.`);
  }

  const rows = await response.json();
  if (!Array.isArray(rows)) throw new Error("The reviews service returned an invalid response.");

  return rows
    .filter((row) => row.document)
    .map(({ document }) => {
      const fields = document.fields || {};
      const rating = Number(readField(fields, "rating", "integerValue"));
      const createdAt = readField(fields, "createdAt", "timestampValue");
      const name = readField(fields, "name", "stringValue");
      const occasion = readField(fields, "occasion", "stringValue");
      const quote = readField(fields, "quote", "stringValue");
      if (!Number.isInteger(rating) || rating < 1 || rating > 5) {
        throw new Error("The reviews service returned an invalid rating.");
      }

      return {
        name,
        detail: occasion,
        rating,
        quote,
        photo: "",
        createdAt,
      };
    });
}

