import { test } from "node:test";
import assert from "node:assert/strict";
import {
  containsIdentifier,
  maskIdentifiers,
} from "../../code/core_engine/privacy.ts";

test("多个连续或分组书写的号码均可隐去，保留其余正文", () => {
  const input = "甲 +86 138-0000-0000，乙 13900000000。";
  assert.ok(containsIdentifier(input));
  assert.equal(maskIdentifiers(input), "甲 〔已隐去〕，乙 〔已隐去〕。");
  assert.equal(maskIdentifiers(maskIdentifiers(input)), maskIdentifiers(input));
});
test("识别模拟证件格式和大小写末位，不校验身份", () => {
  for (const end of ["x", "X", "1"]) {
    assert.equal(maskIdentifiers("99000020000101000" + end), "〔已隐去〕");
  }
});
test("空白、日期、短数字和超长数字保持原样", () => {
  for (const s of ["", "2026-12-24", "21/30", "0138000000001"]) {
    assert.equal(containsIdentifier(s), false);
    assert.equal(maskIdentifiers(s), s);
  }
});
