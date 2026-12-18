import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { Badge as AstryxBadge } from "@astryxdesign/core/Badge";
import { Banner } from "@astryxdesign/core/Banner";
import { Dialog, DialogHeader } from "@astryxdesign/core/Dialog";
import { EmptyState } from "@astryxdesign/core/EmptyState";
import { Spinner } from "@astryxdesign/core/Spinner";
import { TabList, Tab } from "@astryxdesign/core/TabList";
import { Toast } from "@astryxdesign/core/Toast";
import { label } from "../api";

// ---------- toasts
type ToastItem = { id: number; kind: "ok" | "err"; text: string };
const ToastCtx = createContext<(kind: ToastItem["kind"], text: string) => void>(() => {});

export function ToastProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<ToastItem[]>([]);
  const drop = useCallback((id: number) => setItems((x) => x.filter((t) => t.id !== id)), []);
  const push = useCallback((kind: ToastItem["kind"], text: string) => {
    const id = Date.now() + Math.random();
    setItems((x) => [...x, { id, kind, text }]);
  }, []);
  return (
    <ToastCtx.Provider value={push}>
      {children}
      <div className="toasts">
        {items.map((t) => (
          <Toast
            key={t.id}
            body={t.text}
            type={t.kind === "err" ? "error" : "info"}
            isAutoHide
            autoHideDuration={t.kind === "err" ? 7000 : 3500}
            onDismiss={() => drop(t.id)}
          />
        ))}
      </div>
    </ToastCtx.Provider>
  );
}
export const useToast = () => useContext(ToastCtx);

/** Run an async action with error toast + busy flag. */
export function useAction() {
  const toast = useToast();
  const [busy, setBusy] = useState(false);
  const run = useCallback(async <T,>(fn: () => Promise<T>, ok?: string): Promise<T | undefined> => {
    setBusy(true);
    try {
      const r = await fn();
      if (ok) toast("ok", ok);
      return r;
    } catch (e: any) {
      toast("err", e.message || "Something went wrong");
    } finally {
      setBusy(false);
    }
  }, [toast]);
  return { busy, run };
}

/** Load data; returns [data, reload, error]. */
export function useLoad<T>(fn: () => Promise<T>, deps: unknown[]): [T | undefined, () => void, string | null] {
  const [data, setData] = useState<T>();
  const [err, setErr] = useState<string | null>(null);
  const [tick, setTick] = useState(0);
  useEffect(() => {
    let live = true;
    fn().then((d) => live && (setData(d), setErr(null))).catch((e) => live && setErr(e.message));
    return () => { live = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick]);
  return [data, () => setTick((t) => t + 1), err];
}

// ---------- small components
const TONE: Record<string, string> = {
  effective: "good", implemented: "good", operating_effectively: "good", adequate: "good", yes: "good",
  pass: "good", operating_reviewed: "good", design_reviewed: "info", closed: "muted", remediated: "good",
  succeeded: "good", not_effective: "bad", not_implemented: "bad", not_operating_effectively: "bad",
  inadequate: "bad", no: "bad", fail: "bad", failed: "bad", high: "bad", open: "warn",
  insufficient_evidence: "warn", unable_to_assess: "warn", medium: "warn", running: "info", queued: "info",
  design_in_progress: "info", operating_in_progress: "info", design_prepared: "info", operating_prepared: "info",
  low: "muted", not_started: "muted", addressed: "info", accepted: "muted", deficiency: "warn",
  significant: "bad", material: "bad",
};

/** ControlLens tone -> Astryx Badge variant. */
const VARIANT = {
  good: "success", bad: "error", warn: "warning", info: "info", muted: "neutral",
} as const;

export function Badge({ v, text }: { v?: string | null; text?: string }) {
  const tone = (TONE[v ?? ""] ?? "muted") as keyof typeof VARIANT;
  return <AstryxBadge variant={VARIANT[tone]} label={text ?? label(v)} />;
}

export function Modal({ title, onClose, children, wide }: { title: string; onClose: () => void; children: ReactNode; wide?: boolean }) {
  const close = (isOpen: boolean) => { if (!isOpen) onClose(); };
  return (
    <Dialog isOpen onOpenChange={close} width={wide ? 980 : 560} purpose="form">
      <DialogHeader title={title} onOpenChange={close} hasDivider />
      <div className="modal-body">{children}</div>
    </Dialog>
  );
}

export function Empty({ title, children }: { title: string; children?: ReactNode }) {
  return typeof children === "string" || children == null
    ? <EmptyState title={title} description={children ?? undefined} isCompact />
    : <EmptyState title={title} actions={children} isCompact />;
}

export function Loading() { return <div className="loading"><Spinner label="Loading…" /></div>; }

export function ErrorBox({ msg }: { msg: string }) { return <Banner status="error" title={msg} />; }

export function Tabs({ tabs, active, onChange }: { tabs: { key: string; label: string; count?: number }[]; active: string; onChange: (k: string) => void }) {
  return (
    <TabList value={active} onChange={onChange} hasDivider>
      {tabs.map((t) => (
        <Tab
          key={t.key}
          value={t.key}
          label={t.label}
          endContent={t.count ? <AstryxBadge variant="neutral" label={t.count} /> : undefined}
        />
      ))}
    </TabList>
  );
}
