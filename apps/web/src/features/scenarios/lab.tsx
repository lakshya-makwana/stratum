import { useEffect, useRef, useState } from "react";
import { FormProvider, useForm, useWatch } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useSearchParams } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Loading, Failure } from "@/features/analysis/states";
import type { S } from "@/features/analysis/use-analysis";
import { draft, inputs, type Inputs } from "./inputs";
import { Controls, PeriodControls } from "./controls";
import { usePreview, useSaved } from "./use-scenarios";
import { Results } from "./results";
import { SavedScenarios } from "./saved";

export function ScenarioLab({
  dataset,
  demo = false,
}: {
  demo?: boolean;
  dataset: S["Detail"];
}) {
  const params = useSearchParams();
  const form = useForm<Inputs>({
    resolver: zodResolver(inputs),
    defaultValues: draft(dataset, {
      start: params.get("start"),
      end: params.get("end"),
      horizon_days: Number(params.get("days") || 365),
    }),
  });
  const values = useWatch({ control: form.control }) as Inputs;
  const preview = usePreview(dataset, values);
  const store = useSaved(dataset.id);
  const [name, setName] = useState("");
  const top = useRef<HTMLDivElement>(null);
  const { save } = store;
  const { body, query, pending, valid } = preview;
  const { start, end, horizon_days: days } = values;
  useEffect(() => {
    if (!valid) return;
    const search = new URLSearchParams({ start, end, days: String(days) });
    window.history.replaceState(null, "", "?" + search);
  }, [valid, start, end, days]);
  function load(item: S["SavedScenario"]) {
    form.reset(draft(dataset, item.assumptions));
    setName("");
    save.reset();
    window.scrollTo({ top: 0, behavior: "instant" });
    top.current?.focus({ preventScroll: true });
  }
  return (
    <FormProvider {...form}>
      <div ref={top} tabIndex={-1} className="lab">
        <div className="lab-toolbar">
          <PeriodControls dataset={dataset} />
          {!demo && (
            <form
              className="save-form"
              onSubmit={(e) => {
                e.preventDefault();
                if (valid && body && name.trim() && !save.isPending)
                  save.mutate(
                    { ...body, name: name.trim() },
                    { onSuccess: () => setName("") },
                  );
              }}
            >
              <label>
                Scenario name
                <input
                  type="text"
                  placeholder="Enter a name"
                  required
                  maxLength={100}
                  value={name}
                  disabled={save.isPending}
                  onChange={(e) => {
                    setName(e.target.value);
                    save.reset();
                  }}
                />
              </label>
              <Button
                type="submit"
                disabled={!name.trim() || !valid || save.isPending}
              >
                {save.isPending ? "Saving…" : "Save scenario"}
              </Button>
            </form>
          )}
        </div>
        <div className="lab-status" role="status">
          {!body
            ? "Enter an ordered date range, a whole-day horizon and valid adjustments of at least −100%."
            : pending
              ? "Updating projection…"
              : save.error
                ? save.error.message
                : save.isSuccess
                  ? "Last saved · " + save.data.name
                  : query.error
                    ? "Review the inputs below."
                    : "Assumptions apply to the selected horizon. Changes update automatically."}
        </div>
        <div className="lab-grid">
          <Controls
            dataset={dataset}
            result={query.data}
            reset={() => {
              form.reset(draft(dataset));
              save.reset();
              setName("");
            }}
          />
          <div className="lab-output" aria-busy={pending}>
            {query.error ? (
              <Failure error={query.error} retry={query.refetch} />
            ) : query.data ? (
              <Results
                result={query.data}
                synthetic={dataset.source === "synthetic"}
              />
            ) : body ? (
              <Loading />
            ) : (
              <p className="notice">
                Correct the assumptions to calculate a projection.
              </p>
            )}
          </div>
        </div>
        {!demo && <SavedScenarios store={store} load={load} />}
      </div>
    </FormProvider>
  );
}
