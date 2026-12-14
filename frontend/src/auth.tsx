import { useQueryClient } from "@tanstack/react-query";
import { ArrowUpRight, GitBranch, Sprout } from "lucide-react";
import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { api, json, setCsrf, type Auth } from "./api";

import { Dialog, ErrorNotice } from "./common";
export function Login() {
  const [register, setRegister] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  const client = useQueryClient(),
    navigate = useNavigate();
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setBusy(true);
    const form = new FormData(event.currentTarget);
    try {
      const body = {
        username: form.get("username"),
        password: form.get("password"),
        ...(register ? { display_name: form.get("display_name") } : {}),
      };
      const auth = await api<Auth>(
        register ? "/auth/register" : "/auth/login",
        json("POST", body),
      );
      client.clear();
      setCsrf(auth.csrf_token);
      client.setQueryData(["me"], auth);
      navigate("/", { replace: true });
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  }
  return (
    <main className="auth-page">
      <section className="auth-intro">
        <div className="brand">
          <Sprout />
          <strong>ResearchTrail</strong>
        </div>
        <div>
          <p className="eyebrow">研究生的个人科研工作台</p>
          <h1>
            记录实验与阅读，
            <br />
            用证据规划下一步。
          </h1>
          <p>
            把研究问题、原始材料和每次尝试连成一张研究地图。
            <br />
            AI 可根据所选材料整理草稿，结论和贡献由你核对。
          </p>
        </div>
        <div className="auth-foot">
          <span>记录 · 理解 · 成长</span>
          <GitBranch size={38} />
        </div>
      </section>
      <section className="auth-form">
        <span className="small-label">你的个人科研空间</span>
        <h2>{register ? "创建 ResearchTrail 账号" : "欢迎回来"}</h2>
        <p className="muted">
          {register
            ? "创建独立账号，保存自己的研究记录。"
            : "从上一次的思考，继续向前。"}
        </p>
        <form onSubmit={submit}>
          <label>
            用户名
            <input
              name="username"
              required
              pattern="[a-zA-Z0-9_]{3,32}"
              minLength={3}
              maxLength={32}
              autoComplete="username"
              placeholder="3–32 位字母、数字或下划线"
            />
          </label>
          {register && (
            <label>
              显示名称
              <input
                name="display_name"
                required
                maxLength={80}
                placeholder="希望怎样称呼你"
              />
            </label>
          )}
          <label>
            密码
            <input
              name="password"
              type="password"
              required
              minLength={8}
              maxLength={128}
              autoComplete={register ? "new-password" : "current-password"}
              placeholder="至少 8 位"
            />
          </label>
          <ErrorNotice error={error} />
          <button className="primary full" disabled={busy}>
            {busy ? "请稍候…" : register ? "创建账号" : "进入 ResearchTrail"}
            <ArrowUpRight size={18} />
          </button>
        </form>
        <p className="auth-switch">
          {register ? "已有账号？" : "还没有账号？"}
          <button
            className="text-button"
            onClick={() => {
              setRegister(!register);
              setError(null);
            }}
          >
            {register ? "登录" : "创建账号"}
          </button>
        </p>
        <details className="privacy-note">
          <summary>隐私、保存期限与 AI 使用范围</summary>
          <p>
            记录按账号保存在服务器。删除后可恢复，历史版本没有自动清除期限。共用账号的人可以查看和修改同一份数据，请勿在演示账号填写真实资料或密钥。
          </p>
          <p>
            手动记录无需模型。发起 AI
            任务时，所选内容及任务说明会发送给你配置的模型服务，保留期限由服务商决定。研迹不代查论文，也不核实实验真伪。需要清理数据时请联系部署方。
          </p>
        </details>
      </section>
    </main>
  );
}

export function Reauthenticate({
  username,
  onClose,
}: {
  username: string;
  onClose: () => void;
}) {
  const client = useQueryClient();
  const [password, setPassword] = useState("");
  const [error, setError] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const auth = await api<Auth>(
        "/auth/login",
        json("POST", { username, password }),
      );
      setCsrf(auth.csrf_token);
      client.setQueryData(["me"], auth);
      onClose();
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  }
  return (
    <Dialog title="登录已过期" onClose={onClose}>
      <form onSubmit={submit}>
        <p className="muted">当前输入已保留。重新登录后，请再次点击保存。</p>
        <label>
          用户名
          <input value={username} readOnly autoComplete="username" />
        </label>
        <label>
          密码
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            autoComplete="current-password"
          />
        </label>
        <ErrorNotice error={error} />
        <button className="primary" disabled={busy}>
          {busy ? "登录中…" : "重新登录"}
        </button>
      </form>
    </Dialog>
  );
}
