def _replace(source: str, original: str, replacement: str, count: int = 1) -> str:
    if source.count(original) != count:
        raise ValueError(f"The upstream waitlist changed near {original[:48]!r}.")
    return source.replace(original, replacement)


def _replace_block(source: str, start: str, end: str, replacement: str) -> str:
    if source.count(start) != 1 or source.count(end) != 1:
        raise ValueError(
            f"Could not identify the upstream block starting at {start!r}."
        )
    before, block = source.split(start)
    if end not in block:
        raise ValueError(f"Missing end marker for {start!r}.")
    return before + replacement + end + block.split(end, 1)[1]


def adapt_services(bundle: str) -> str:
    demo_services = """
const demoProfile = Object.freeze({
  name: 'Demo Visitor', age: '21', city: 'Demo City', education: 'university',
  university: 'Example University', notes: 'Preview profile'
});
async function Fw() {
  const asset = Nb();
  Ib(asset);
  return {
    ...demoProfile, asset, registered: false, profileComplete: false, uuid: 'demo',
    aheadCount: 0, memberNumber: 1, referralUrl: 'https://learnwithzero.com/'
  };
}
async function Iw() { return {ok: true, asset: Nb(), position: 0}; }
"""
    bundle = _replace_block(bundle, "var lw=`", "Y.registerPlugin(rw);", demo_services)
    bundle = _replace(bundle, "Aw(),(()=>{try{console.log", "(()=>{try{console.log")
    bundle = _replace_block(
        bundle,
        "E.type=`email`,E.name=`email`",
        "let D=document.createElement(`button`);D.className=`eg-submit eg-btn`",
        "E.type=`text`,E.readOnly=true,E.tabIndex=-1,E.autocomplete=`off`,"
        "E.setAttribute(`aria-label`,`Demo profile`),E.value=`Demo profile`,"
        "E.style.fontSize=`${m}px`;",
    )
    bundle = _replace_block(
        bundle,
        "async function H(){if(P)return;let e=(E.value||``).trim();",
        "T.addEventListener(`submit`,e=>{e.preventDefault(),H()})",
        "function H(){if(!P&&re)re(`preview@example.invalid`)}",
    )
    bundle = _replace(
        bundle, "N&&E.focus({preventScroll:!0})", "N&&D.focus({preventScroll:!0})"
    )
    bundle = _replace(
        bundle,
        "setInitialEmail:e=>{typeof e==`string`&&(E.value=e)}",
        "setInitialEmail:()=>{}",
    )
    bundle = _replace(
        bundle, "w.textContent=`Join Beta`", "w.textContent=`Preview beta`"
    )
    bundle = _replace(bundle, "`Join Beta`", "`Continue`", 5)
    bundle = _replace(bundle, "t.textContent=`Joined`", "t.textContent=`Ready`")
    bundle = _replace(
        bundle, "Be the first one to be onboard", "Preview your demo profile"
    )
    bundle = _replace(bundle, "You're on the list.", "Your demo is ready.")
    bundle = _replace(
        bundle,
        "We'll be in touch soon. Until then, keep dreaming.",
        "Your sample certificate is ready to view.",
    )
    bundle = _replace(
        bundle,
        '        <div class="jf-status"',
        '        <p style="font:14px/1.4 Inter,sans-serif;margin:0;color:#454545">'
        "Demo profile with sample details. Preview your certificate below. "
        '<a href="https://learnwithzero.com/" target="_blank" rel="noopener noreferrer">'
        'Join the official beta</a></p>\n        <div class="jf-status"',
    )
    bundle = _replace(
        bundle,
        "if(o)for(let e of p.querySelectorAll(`input, select, textarea`)){"
        "let t=o[e.name];typeof t==`string`&&t.length&&(e.value=t)}",
        "for(const field of p.querySelectorAll(`input, textarea`)){"
        "field.value=demoProfile[field.name]||``;field.readOnly=true;field.tabIndex=-1;"
        "field.autocomplete=`off`}x.disabled=true;",
    )
    bundle = _replace(
        bundle,
        "let e=p.querySelector(`input, select, textarea`);e&&e.focus({preventScroll:!0})",
        "_.focus({preventScroll:true})",
    )
    bundle = _replace(bundle, "Beta is open to everyone.", "Explore the demo.")
    bundle = _replace(
        bundle,
        'rel="noopener">Start now</a>',
        'rel="noopener noreferrer">Official beta</a>',
    )
    bundle = _replace(bundle, ">Share to move up</p>", ">Share the experience</p>")
    bundle = _replace(bundle, ">ahead of you.</p>", ">ahead in this demo.</p>")
    bundle = _replace(
        bundle,
        "this is the first education thing i've seen that actually looks pretty cool. i just joined the beta, wanna do it with me?",
        "Explore the Zero interactive experience.",
    )
    return bundle
