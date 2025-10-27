let token = null;
document.getElementById("btnLogin").onclick = async ()=>{
  const u=document.getElementById("username").value;
  const p=document.getElementById("password").value;
  const res = await fetch("/api/login",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({username:u,password:p})});
  if(res.ok){ const j = await res.json(); token = j.token; document.getElementById("login").style.display="none"; document.getElementById("app").style.display="block"; loadAnalytics(); loadStudents(); }
  else { alert("Login failed") }
}
async function loadAnalytics(){
  const res = await fetch("/api/analytics",{headers:{"Authorization":"Bearer "+token}});
  if(!res.ok) return;
  const j = await res.json();
  const labels = Object.keys(j.by_course);
  const data = Object.values(j.by_course);
  const ctx = document.getElementById("chart").getContext("2d");
  new Chart(ctx, { type: "bar", data: { labels, datasets: [{ label: "Students per course", data }] } });
  document.getElementById("summary").innerText = j.summary;
}
async function loadStudents(){
  const res = await fetch("/api/students",{headers:{"Authorization":"Bearer "+token}});
  if(!res.ok) return;
  const arr = await res.json();
  const table = document.getElementById("students");
  table.innerHTML = "<tr class='bg-gray-100'><th class='p-2'>ID</th><th class='p-2'>Name</th><th class='p-2'>Course</th><th class='p-2'>Year</th><th class='p-2'>Email</th></tr>";
  arr.forEach(s=>{
    const tr = document.createElement("tr");
    tr.innerHTML = `<td class='p-2'>${s.id}</td><td class='p-2'>${s.first_name} ${s.last_name}</td><td class='p-2'>${s.course}</td><td class='p-2'>${s.year_level}</td><td class='p-2'>${s.email||""}</td>`;
    table.appendChild(tr);
  });
}
document.getElementById("btnRefresh").onclick = ()=>{ loadAnalytics(); loadStudents(); }
document.getElementById("btnImport").onclick = async ()=>{
  const f = document.getElementById("csvfile").files[0];
  if(!f){ alert("Select a CSV file"); return; }
  const fd = new FormData(); fd.append("file", f);
  const res = await fetch("/api/import_csv",{method:"POST", headers:{"Authorization":"Bearer "+token}, body: fd});
  if(res.ok){ alert("Imported"); loadStudents(); loadAnalytics(); } else alert("Import failed");
}
document.getElementById("btnExport").onclick = ()=>{
  window.location="/api/export_csv";
}
