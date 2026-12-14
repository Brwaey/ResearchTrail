import { Info, ShieldAlert, TriangleAlert } from "lucide-react";
import { containsIdentifier } from "../../code/core_engine/privacy";
import type { AIPreview } from "./ai";

export function SendNotice({
  preview,
  instructions = [],
}: {
  preview: AIPreview;
  instructions?: string[];
}) {
  const texts = [
    ...preview.materials.map((m) => m.text ?? ""),
    ...instructions,
  ];
  const identifiers = texts.some(containsIdentifier);
  const professional = texts.some((t) =>
    /诊断|用药|处方|医疗建议|法律意见|法律建议|投资建议|金融建议|medical advice|legal advice|investment advice/i.test(
      t,
    ),
  );
  return (
    <div role="status" className="send-notice">
      <p>
        <Info size={16} aria-hidden="true" />{" "}
        目前仅预览。确认后，所选片段和任务说明将发给下方模型服务，保留期限由服务商决定。请核对原文后再采纳。
      </p>
      {professional && (
        <p className="notice">
          <TriangleAlert size={16} aria-hidden="true" />{" "}
          专业判断提醒　模型只整理研究材料，不能代替诊疗、法律或投资意见。请向相应专业人士核实。
        </p>
      )}
      {identifiers && (
        <p className="error">
          <ShieldAlert size={16} aria-hidden="true" />{" "}
          隐私风险　发现疑似手机号或身份证号。请先取消勾选相关字段，或在记录中隐去号码、保存后重新选材。此提示不会修改原文或阻止发送。
        </p>
      )}
    </div>
  );
}
