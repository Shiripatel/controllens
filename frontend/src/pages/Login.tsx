import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Banner } from "@astryxdesign/core/Banner";
import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { Text } from "@astryxdesign/core/Text";
import { TextInput } from "@astryxdesign/core/TextInput";
import { api, auth } from "../api";
import { useAuth } from "../App";

export default function Login() {
  const { setUser } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit() {
    setBusy(true);
    setErr("");
    try {
      const r = await api.post("/auth/login", { email, password });
      auth.set(r.token);
      setUser(r.user);
      nav("/home");
    } catch (e: any) {
      setErr(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="login">
      <div className="login-art">
        <Heading level={1}>ControlLens</Heading>
        <Heading level={2}>Agentic ITGC testing, with every decision traceable.</Heading>
        <ul>
          <li><Text>AI agents draft design, operating effectiveness and review work</Text></li>
          <li><Text>Every claim is tied to a quote in your evidence, and checked</Text></li>
          <li><Text>People confirm conclusions and sign off, agents never do</Text></li>
        </ul>
      </div>
      <form className="login-card" onSubmit={(e) => { e.preventDefault(); submit(); }}>
        <Heading level={2}>Sign in to ControlLens</Heading>
        <Text color="secondary">Use your work email to open your audit workspace.</Text>
        <TextInput
          label="Email"
          type="email"
          value={email}
          onChange={setEmail}
          hasAutoFocus
          isRequired
          htmlName="email"
        />
        <TextInput
          label="Password"
          type="password"
          value={password}
          onChange={setPassword}
          isRequired
          htmlName="password"
          onEnter={submit}
        />
        {err && <Banner status="error" title={err} />}
        <Button label={busy ? "Signing in…" : "Sign in"} variant="primary" isDisabled={busy} isLoading={busy} clickAction={submit} />
      </form>
    </div>
  );
}
