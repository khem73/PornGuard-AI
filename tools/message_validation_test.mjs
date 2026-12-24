import { validateMessage, ALLOWED_MESSAGE_TYPES } from "../extension/message_validation.js";

let pass=0, fail=0, failures=[];
function check(name, actual, expected) {
  const ok = JSON.stringify(actual) === JSON.stringify(expected);
  if (ok) pass++; else { fail++; failures.push({name, actual, expected}); }
}

check("unknown type", validateMessage({type:"foo"}, {url:"chrome-extension://x"}), {ok:false, reason:"unknown-type"});
check("invalid sender", validateMessage({type:"status"}, {}), {ok:false, reason:"invalid-sender"});
check("valid status", validateMessage({type:"status"}, {url:"chrome-extension://x"}), {ok:true});
check("revoke clear rejects website content script", validateMessage(
  {type:"revokeAndClearPrivacyData"}, {url:"https://example.test/page", tab:{id:1}}
), {ok:false, reason:"extension-page-required"});
check("revoke clear accepts extension page", validateMessage(
  {type:"revokeAndClearPrivacyData"}, {url:"chrome-extension://extension-id/dashboard.html"}
), {ok:true});
check("aiSiteExit requires tab", validateMessage({type:"aiSiteExit", category:"explicit"}, {url:"chrome-extension://x"}), {ok:false, reason:"site-exit-requires-tab"});
check("aiSiteExit invalid category", validateMessage({type:"aiSiteExit", category:"foo"}, {tab:{id:1}, url:"chrome-extension://x"}), {ok:false, reason:"invalid-site-exit-category"});
check("aiSiteExit valid", validateMessage({type:"aiSiteExit", category:"explicit"}, {tab:{id:1}, url:"chrome-extension://x"}), {ok:true});
check("allowed types count", ALLOWED_MESSAGE_TYPES.length > 0, true);

console.log(`passed=${pass} failed=${fail}`);
if (fail) { console.log(JSON.stringify(failures)); process.exit(1); }