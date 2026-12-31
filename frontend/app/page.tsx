"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";

export default function Home() {
  const [result, setResult] = useState("Connecting...");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function testConnection() {
      try {
        const data = await apiRequest<unknown>("/tools");

        setResult(JSON.stringify(data, null, 2));
      } catch (error) {
        setResult(
          error instanceof Error
            ? error.message
            : "Backend connection failed."
        );
      } finally {
        setLoading(false);
      }
    }

    testConnection();
  }, []);

  return (
    <main className="min-h-screen bg-slate-950 p-8 text-white">
      <div className="mx-auto max-w-3xl">
        <h1 className="text-3xl font-bold">
          AWS AI Agent
        </h1>

        <p className="mt-2 text-slate-400">
          General Purpose AI Agent Dashboard
        </p>

        <div className="mt-8 rounded-xl border border-slate-700 p-6">
          <h2 className="text-xl font-semibold">
            Backend Connection
          </h2>

          <p className="mt-3 text-slate-300">
            {loading ? "Checking connection..." : "Response:"}
          </p>

          <pre className="mt-4 overflow-auto rounded-lg bg-slate-900 p-4 text-sm">
            {result}
          </pre>
        </div>
      </div>
    </main>
  );
}