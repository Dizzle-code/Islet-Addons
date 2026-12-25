async function refresh(islet) {
  const repository = islet.settings.repository.trim();
  if (!/^[\w.-]+\/[\w.-]+$/.test(repository)) return { status: "Enter a repository" };

  const answer = await islet.fetchJSON(`https://api.github.com/repos/${repository}/actions/runs?per_page=12`);
  const runs = answer.workflow_runs;
  if (runs.length === 0) return { title: repository, status: "No runs yet" };

  const latest = runs[0];
  const isRunning = latest.status !== "completed";
  const hasFailed = ["failure", "timed_out", "startup_failure"].includes(latest.conclusion);
  const finished = runs.filter(run => run.status === "completed");
  const passed = finished.filter(run => run.conclusion === "success").length;

  return {
    title: repository.split("/")[1],
    status: `${latest.name} #${latest.run_number} ${isRunning ? "running" : latest.conclusion}`,
    live: isRunning,
    level: isRunning ? "normal" : hasFailed ? "error" : latest.conclusion === "success" ? "done" : "normal",
    progress: finished.length ? passed / finished.length : undefined,
    value: finished.length ? `${passed}/${finished.length}` : undefined,
    rows: runs.slice(0, 5).map(run => ({
      label: run.name,
      value: run.status === "completed" ? run.conclusion : "running",
      alert: run.conclusion === "failure",
    })),
  };
}
