// Local hints, not identity verification. Never send the matched text to telemetry.
const sensitive =
  /(?<![0-9])(?:[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]|(?:\+?86[ -]?)?1[3-9]\d[ -]?\d{4}[ -]?\d{4})(?![0-9])/;
const allSensitive = new RegExp(sensitive.source, "g");

export function containsIdentifier(text: string): boolean {
  return sensitive.test(text);
}

export function maskIdentifiers(text: string): string {
  return text.replace(allSensitive, "〔已隐去〕");
}
