#include "lib.jsx"
(function () { try { var A = RV.args(); if (app.project.file.name.indexOf(A.projeto) != 0 || app.project.dirty) throw "não fecho: " + app.project.file.name + " dirty=" + app.project.dirty; RV.log("fechando " + app.project.file.name); app.quit(); } catch (e) { RV.log("ERRO " + RV.err(e)); } })();
