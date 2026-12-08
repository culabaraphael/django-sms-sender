from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import SMSForm
from .models import SMSLog
from .services import SMSError, send_sms


def index(request):
    if request.method == "POST":
        form = SMSForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data["phone"]
            text = form.cleaned_data["message"]
            try:
                batch_id = send_sms(phone, text)
            except SMSError as exc:
                SMSLog.objects.create(phone=phone, message=text, status=SMSLog.Status.FAILED, detail=str(exc))
                messages.error(request, str(exc))
            else:
                SMSLog.objects.create(phone=phone, message=text, status=SMSLog.Status.SUBMITTED, batch_id=batch_id)
                messages.success(
                    request,
                    "Message submitted to the SMS provider. "
                    "This does not confirm that it was delivered.",
                )
                return redirect("index")  # Post/Redirect/Get: refresh will not resend
    else:
        form = SMSForm()

    history = SMSLog.objects.all()[:10]
    return render(request, "sms_app/index.html", {"form": form, "history": history})
