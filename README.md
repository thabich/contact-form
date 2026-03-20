The project currently expects a Hugo website in ../website
This can be modified in the docker-compose file.

The project is not ment to run in a Docker container as it is.
The provided docker environmet is for testing only.

An example partial for hugo can be found below:

```html
<div id="contact-placeholder" class="contact_block">

  <p>
    {{ printf (i18n "contactPrivacyNotice") }}
  </p>

  <button id="accept-contact">
    {{ i18n "contactActivateButton" }}
  </button>

</div>

<div id="contact-form-container" style="display:none;">
  <form id="contact-form" method="post" action="/contact">
    <!-- CSRF-Token -->
    <input id="csrf_token" name="csrf_token" type="hidden" value="GENERATED_CSRF_TOKEN">

    <div class="form-group">
      <label for="name">{{ i18n "name" }}</label>
      <input type="text" id="name" name="name"
             placeholder="{{ i18n "name" }}"
             required maxlength="50"
             pattern="[A-Za-zÄÖÜäöüß\s\-]+"
             title="{{ i18n "validate_name" }}">
    </div>

    <div class="form-group">
      <label for="email">{{ i18n "email" }}</label>
      <input type="email" id="email" name="email"
             placeholder="{{ i18n "email" }}"
             required maxlength="120">
    </div>

    <div class="form-group">
      <label for="subject">{{ i18n "subject" }}</label>
      <input type="text" id="subject" name="subject"
             placeholder="{{ i18n "subject" }}"
             required maxlength="100">
    </div>

    <div class="form-group">
      <label for="message">{{ i18n "message" }}</label>
      <textarea id="message" name="message"
                placeholder="{{ i18n "message" }}"
                required minlength="10" maxlength="2000"></textarea>
    </div>

    <div id="captcha-container" class="form-group"></div>

    <div class="form-actions">
      <button type="submit">{{ i18n "submit" }}</button>
    </div>
  </form>

  <div id="form-result"></div>
</div>


<script>
document.addEventListener("DOMContentLoaded", function() {
    document.getElementById("accept-contact").addEventListener("click", function() {
      loadContactForm();
    });
  });

function loadContactForm() {
  const container = document.getElementById("contact-form-container");
  const placeholder = document.getElementById("contact-placeholder");

  placeholder.style.display = "none";
  container.style.display = "block";

  // hCaptcha Script laden
  const script = document.createElement("script");
  script.src = "https://hcaptcha.com/1/api.js";
  script.async = true;
  script.defer = true;

  script.onload = () => {
    hcaptcha.render("captcha-container", {
      sitekey: "{{ $.Site.Params.contact.hcaptcha_site_key }}"
    });
  };

  document.body.appendChild(script);
  fetch("/contact/csrf-token").then(r => r.json()).then(data => {
    document.getElementById("csrf_token").value = data.csrf_token;
});
}

document.addEventListener("DOMContentLoaded", function() {

  const form = document.getElementById("contact-form");
  const resultDiv = document.getElementById("form-result");

  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    resultDiv.innerHTML = "...";

    const formData = new FormData(form);

    const tokenEl = document.querySelector("[name='h-captcha-response']");
    if (tokenEl) {
      formData.append("h-captcha-response", tokenEl.value);
    }

    try {
      const res = await fetch("/contact", {
        method: "POST",
        body: formData
      });

      const data = await res.json();

      if (data.success) {
        resultDiv.innerHTML = "{{ i18n "mail_success" }}";
        form.reset();
        if (window.hcaptcha) hcaptcha.reset();
      } else {
        resultDiv.innerHTML = data.message || "{{ i18n "mail_fail" }}";
      }

    } catch {
      resultDiv.innerHTML = "{{ i18n "mail_fail" }}";
    }
  });

});
</script>
```
