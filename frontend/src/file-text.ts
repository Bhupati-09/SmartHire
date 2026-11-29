import { GlobalWorkerOptions, getDocument } from "pdfjs-dist";
import pdfWorkerUrl from "pdfjs-dist/build/pdf.worker.min.mjs?url";
import * as mammoth from "mammoth/mammoth.browser";

GlobalWorkerOptions.workerSrc = pdfWorkerUrl;

export const MAX_FILE_BYTES = 5 * 1024 * 1024;
export const MAX_TEXT_LENGTH = 25_000;
export const ACCEPTED_FILE_TYPES = ".pdf,.docx,.txt";

export function getFileError(file: File): string | null {
  const extension = file.name.toLowerCase().split(".").pop();
  if (!extension || !["pdf", "docx", "txt"].includes(extension)) {
    return "Choose a PDF, DOCX, or TXT file.";
  }
  if (file.size === 0) return "This file is empty. Choose another file.";
  if (file.size > MAX_FILE_BYTES) return "Files must be 5 MB or smaller.";
  return null;
}

export async function extractText(file: File): Promise<string> {
  const error = getFileError(file);
  if (error) throw new Error(error);

  const extension = file.name.toLowerCase().split(".").pop();
  if (extension === "txt") {
    const text = (await file.text()).replace(/^\uFEFF/, "").trim();
    if (!text) throw new Error("No readable text was found in that file.");
    return text;
  }

  if (extension === "pdf") {
    const bytes = new Uint8Array(await file.arrayBuffer());
    const pdf = await getDocument({ data: bytes }).promise;
    const pages: string[] = [];
    for (let pageNumber = 1; pageNumber <= pdf.numPages; pageNumber += 1) {
      const page = await pdf.getPage(pageNumber);
      const content = await page.getTextContent();
      pages.push(content.items.map((item) => ("str" in item ? item.str : "")).join(" "));
    }
    const text = pages.join("\n").trim();
    if (!text) throw new Error("No readable text was found. Scanned PDFs need OCR and cannot be analyzed yet.");
    return text;
  }

  if (extension === "docx") {
    const result = await mammoth.extractRawText({ arrayBuffer: await file.arrayBuffer() });
    const text = result.value.trim();
    if (!text) throw new Error("No readable text was found in that document.");
    return text;
  }

  throw new Error("Choose a PDF, DOCX, or TXT file.");
}
