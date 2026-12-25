function until(date) {
  const minutes = Math.max(0, Math.round((new Date(date) - Date.now()) / 60000));
  if (minutes < 60) return `${minutes}m`;
  if (minutes < 48 * 60) return `${Math.floor(minutes / 60)}h ${minutes % 60}m`;
  return `${Math.floor(minutes / 1440)} days`;
}

async function refresh(islet) {
  const answer = await islet.fetchJSON("https://ll.thespacedevs.com/2.3.0/launches/upcoming/?limit=4&mode=list&hide_recent_previous=true");
  const launches = answer.results.filter(launch => new Date(launch.net) > Date.now());
  if (launches.length === 0) return { status: "Nothing planned" };

  // Names look like "Falcon 9 Block 5 | Starlink Group 1-2".
  const [rocket, mission] = launches[0].name.split(" | ");
  return {
    title: mission || rocket,
    status: rocket,
    value: until(launches[0].net),
    live: new Date(launches[0].net) - Date.now() < 60 * 60000,
    rows: launches.map(launch => ({ label: launch.name.split(" | ").pop(), value: until(launch.net) })),
  };
}
