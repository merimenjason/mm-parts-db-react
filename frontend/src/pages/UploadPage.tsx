import { useMutation, useQueryClient } from "@tanstack/react-query";
import { ChangeEvent, useState } from "react";
import { api } from "../api/client";
import { useIngestJobs } from "../api/hooks";
import type { IngestJob, IngestRow } from "../api/types";

const sgd = (n: number) =>
  n.toLocaleString("en-SG", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

function ReviewForm({ job, onDone }: { job: IngestJob; onDone: () => void }) {
  const [header, setHeader] = useState({
    source_file: job.header?.source_file ?? job.filename,
    supplier: job.header?.supplier ?? "",
    invoice_no: job.header?.invoice_no ?? "",
    invoice_date: job.header?.invoice_date ?? "",
    vehicle: job.header?.vehicle ?? "",
    chassis: job.header?.chassis ?? "",
  });
  const [rows, setRows] = useState<IngestRow[]>(job.rows ?? []);
  const [error, setError] = useState<string | null>(null);

  const confirm = useMutation({
    mutationFn: () =>
      api(`/api/ingest/jobs/${job.id}/confirm`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...header, rows }),
      }),
    onSuccess: onDone,
    onError: (e) => setError(e instanceof Error ? e.message : "Import failed"),
  });

  const setRow = (i: number, patch: Partial<IngestRow>) =>
    setRows(rows.map((r, j) => (j === i ? { ...r, ...patch } : r)));

  const headerField = (key: keyof typeof header, label: string) => (
    <label className="review-field">
      <span>{label}</span>
      <input
        value={header[key]}
        onChange={(e) => setHeader({ ...header, [key]: e.target.value })}
      />
    </label>
  );

  return (
    <div className="review">
      <div className="review-header">
        {headerField("source_file", "Source file")}
        {headerField("supplier", "Supplier")}
        {headerField("invoice_no", "Invoice no.")}
        {headerField("invoice_date", "Invoice date")}
        {headerField("vehicle", "Vehicle")}
        {headerField("chassis", "Chassis / reg")}
      </div>
      <table className="ledger">
        <thead>
          <tr><th>Description</th><th>Part no.</th><th>Price (SGD)</th><th></th></tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              <td>
                <input value={r.description} onChange={(e) => setRow(i, { description: e.target.value })} />
              </td>
              <td>
                <input value={r.part_no ?? ""} onChange={(e) => setRow(i, { part_no: e.target.value || null })} />
              </td>
              <td>
                <input
                  type="number"
                  step="0.01"
                  value={r.price}
                  onChange={(e) => setRow(i, { price: Number(e.target.value) })}
                />
              </td>
              <td>
                <button className="row-remove" onClick={() => setRows(rows.filter((_, j) => j !== i))}>
                  Remove
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="review-actions">
        <button
          className="secondary"
          onClick={() => setRows([...rows, { description: "", part_no: null, price: 0 }])}
        >
          Add row
        </button>
        <button
          className="primary"
          disabled={confirm.isPending || rows.length === 0}
          onClick={() => confirm.mutate()}
        >
          {confirm.isPending ? "Importing…" : `Import ${rows.length} line items`}
        </button>
      </div>
      {error && <p className="gate-error show">{error}</p>}
    </div>
  );
}

export function UploadPage() {
  const queryClient = useQueryClient();
  const { data: jobs } = useIngestJobs();
  const [openJob, setOpenJob] = useState<number | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const upload = useMutation({
    mutationFn: (file: File) => {
      const body = new FormData();
      body.append("file", file);
      return api<IngestJob>("/api/ingest/upload", { method: "POST", body });
    },
    onSuccess: (job) => {
      setUploadError(null);
      setOpenJob(job.id);
      queryClient.invalidateQueries({ queryKey: ["ingestJobs"] });
    },
    onError: (e) => setUploadError(e instanceof Error ? e.message : "Upload failed"),
  });

  const onFile = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) upload.mutate(file);
    e.target.value = "";
  };

  const refreshAll = () => {
    setOpenJob(null);
    queryClient.invalidateQueries();
  };

  return (
    <>
      <p className="flag-note">
        Upload a supplier PDF and the parser drafts the line items for you. Nothing
        enters the ledger until you review and confirm — fix descriptions, drop junk
        rows, then import. Medians and flags update immediately.
      </p>
      <div className="controls">
        <label className="upload-btn">
          {upload.isPending ? "Parsing…" : "Upload invoice PDF"}
          <input type="file" accept="application/pdf" onChange={onFile} hidden />
        </label>
        {uploadError && <span className="gate-error show">{uploadError}</span>}
      </div>
      <div className="job-list">
        {jobs?.map((job) => (
          <div key={job.id} className={`job status-${job.status}`}>
            <div className="job-row">
              <span className={`badge ${job.status === "confirmed" ? "low" : job.status === "failed" ? "high" : "typical"}`}>
                {job.status}
              </span>
              <span className="job-name">{job.filename}</span>
              <span className="mono job-meta">
                {job.rows?.length ?? 0} rows · {new Date(job.created_at).toLocaleString()}
              </span>
              {job.status === "parsed" && (
                <button
                  className="secondary"
                  onClick={() => setOpenJob(openJob === job.id ? null : job.id)}
                >
                  {openJob === job.id ? "Hide review" : "Review & import"}
                </button>
              )}
            </div>
            {job.error && <p className="job-warning mono">{job.error}</p>}
            {openJob === job.id && job.status === "parsed" && (
              <ReviewForm job={job} onDone={refreshAll} />
            )}
          </div>
        ))}
        {jobs?.length === 0 && (
          <div className="empty">No uploads yet. Drop the first invoice PDF above.</div>
        )}
      </div>
    </>
  );
}
