import { AlertTriangle, CheckCircle2 } from "lucide-react";
import { Chip, Facts, Panel, PanelBody, PanelHeader } from "@/components/ui";
import { fmtDate, fmtNumber, pandasFreqLabel } from "@/lib/format";

const METRIC_KIND = {
  flow: "Amount: rows on the same date are added up",
  level: "Reading: rows on the same date are averaged",
};

/**
 * What the backend changed while preparing the history for training
 * (forecast response's data_preparation block): typo dates excluded,
 * spikes replaced, empty periods counted as 0, records totalled per day…
 */
export default function DataChecks({ prep, className }) {
  if (!prep) return null;
  const warnings = prep.warnings || [];
  const range = prep.date_range;
  return (
    <Panel className={className}>
      <PanelHeader
        title="Data checks"
        subtitle="Changes made to the history before the models were trained"
        actions={<Chip tone={warnings.length ? "warn" : "ok"}>{warnings.length ? `${warnings.length} to review` : "No issues"}</Chip>}
      />
      {warnings.length === 0 ? (
        <div className="flex items-center gap-2.5 px-4 py-3 text-[13px] text-ink-2">
          <CheckCircle2 className="h-4 w-4 text-ok" /> The history was used as uploaded. No dates, values or periods needed correcting.
        </div>
      ) : (
        <ul className="divide-y divide-line">
          {warnings.map((w, i) => (
            <li key={i} className="flex gap-2.5 px-4 py-2.5">
              <AlertTriangle className="mt-px h-4 w-4 shrink-0 text-warn" />
              <p className="min-w-0 flex-1 text-[13px] text-ink">{w}</p>
            </li>
          ))}
        </ul>
      )}
      <PanelBody className="border-t border-line py-2">
        <Facts
          items={[
            range && ["History used", `${fmtDate(range.start)} – ${fmtDate(range.end)}`],
            ["Frequency", pandasFreqLabel(prep.inferred_frequency)],
            prep.metric_kind && ["Target treated as", METRIC_KIND[prep.metric_kind] || prep.metric_kind],
            prep.original_rows != null && prep.final_rows != null && [
              "Rows",
              `${fmtNumber(prep.original_rows)} uploaded → ${fmtNumber(prep.final_rows)} periods`,
            ],
          ]}
        />
      </PanelBody>
    </Panel>
  );
}
