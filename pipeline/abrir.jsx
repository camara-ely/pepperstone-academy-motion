#include "lib.jsx"
// opens args.aep (refuses if another project has unsaved changes) and relinks its footage to args.template_dir
(function () { try { var A = RV.args(), f = new File(A.aep); if (!f.exists) throw "file not found " + A.aep;
  if (!(app.project.file && app.project.file.fsName == f.fsName)) { if (app.project.dirty && app.project.numItems) throw "another project has unsaved changes: " + (app.project.file ? app.project.file.name : "untitled"); app.beginSuppressDialogs(); try { app.open(f); } finally { app.endSuppressDialogs(false); } }
  var r = RV.relink(A.template_dir); app.project.save(); RV.log("open " + app.project.file.name + " | " + r); } catch (e) { RV.log("ERRO " + RV.err(e)); } })();
