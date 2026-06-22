import json
import time
from hashlib import sha256

from django.db.models import F, Max
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import ChatMessage, Consultation, DoctorStatus, PatientRecord


class Blockchain:
    # difficulty of our PoW algorithm
    difficulty = 2

    def __init__(self):
        self.unconfirmed_transactions = []
        self.chain = []
        self.create_genesis_block()

    def create_genesis_block(self):
        """
        A function to generate genesis block and appends it to
        the chain. The block has index 0, previous_hash as 0, and
        a valid hash.
        """
        genesis_block = Block(0, [], time.time(), "0")
        genesis_block.hash = genesis_block.compute_hash()
        self.chain.append(genesis_block)

    @property
    def last_block(self):
        return self.chain[-1]

    def add_block(self, block, proof):
        """
        A function that adds the block to the chain after verification.
        Verification includes:
        * Checking if the proof is valid.
        * The previous_hash referred in the block and the hash of latest block
          in the chain match.
        """
        previous_hash = self.last_block.hash

        if previous_hash != block.previous_hash:
            return False

        if not self.is_valid_proof(block, proof):
            return False

        block.hash = proof
        self.chain.append(block)
        return True

    def is_valid_proof(self, block, block_hash):
        """
        Check if block_hash is valid hash of block and satisfies
        the difficulty criteria.
        """
        return (
            block_hash.startswith('0' * Blockchain.difficulty)
            and block_hash == block.compute_hash()
        )

    def proof_of_work(self, block):
        """
        Function that tries different values of nonce to get a hash
        that satisfies our difficulty criteria.
        """
        block.nonce = 0

        computed_hash = block.compute_hash()
        while not computed_hash.startswith('0' * Blockchain.difficulty):
            block.nonce += 1
            computed_hash = block.compute_hash()

        return computed_hash

    def add_new_transaction(self, transaction):
        self.unconfirmed_transactions.append(transaction)

    def mine(self):
        """
        This function serves as an interface to add the pending
        transactions to the blockchain by adding them to the block
        and figuring out Proof Of Work.
        """
        if not self.unconfirmed_transactions:
            return False

        last_block = self.last_block

        new_block = Block(
            index=last_block.index + 1,
            transactions=self.unconfirmed_transactions,
            timestamp=time.time(),
            previous_hash=last_block.hash,
        )

        proof = self.proof_of_work(new_block)
        self.add_block(new_block, proof)

        self.unconfirmed_transactions = []
        return proof


class Block:
    def __init__(self, index, transactions, timestamp, previous_hash):
        self.index = index
        self.transactions = transactions
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.nonce = 0

    def compute_hash(self):
        """
        A function that return the hash of the block contents.
        """
        block_string = json.dumps(self.__dict__, sort_keys=True)
        return sha256(block_string.encode()).hexdigest()


def AccessData(request):
    return render(request, 'AccessData.html', {})


def index(request):
    return render(request, 'index.html', {})


def CreateProfile(request):
    return render(request, 'CreateProfile.html', {})


def Hospital(request):
    return render(request, 'Hospital.html', {})


def Patient(request):
    return render(request, 'Patient.html', {})


def _doctor_display_name(doctor_name):
    return doctor_name.replace('Hospital', 'Hospital ')


def _ensure_doctor_status(doctor_name):
    status, _ = DoctorStatus.objects.get_or_create(
        doctor_name=doctor_name,
        defaults={'display_name': _doctor_display_name(doctor_name)},
    )
    return status


def _next_patient_id():
    latest = PatientRecord.objects.aggregate(max_id=Max('patient_id'))['max_id']
    return (latest or 0) + 1


def _patient_table(records, include_private=True):
    headers = [
        'Patient ID',
        'Patient Name',
        'Age',
        'Problem Description',
        'Profile Date',
        'Access Control',
        'Gender',
        'Contact No',
    ]
    if include_private:
        headers.extend(['Address', 'Block Chain Hashcode', 'Revenue'])

    table = '<table border=1 align=center width=100%><tr>'
    for header in headers:
        table += '<th>{}</th>'.format(header)
    table += '</tr>'

    for patient in records:
        table += '<tr>'
        table += '<td>{}</td>'.format(patient.patient_id)
        table += '<td>{}</td>'.format(patient.patient_name)
        table += '<td>{}</td>'.format(patient.age)
        table += '<td>{}</td>'.format(patient.problem_desc)
        table += '<td>{}</td>'.format(patient.profile_date)
        table += '<td>{}</td>'.format(patient.access_data)
        table += '<td>{}</td>'.format(patient.gender)
        table += '<td>{}</td>'.format(patient.contact_no)
        if include_private:
            table += '<td>{}</td>'.format(patient.address)
            table += '<td>{}</td>'.format(patient.blockchain_hash)
            table += '<td>{}</td>'.format(patient.revenue)
        table += '</tr>'

    table += '</table>'
    return table


def _patient_dashboard_context(patient, message=''):
    doctors = []
    for doctor_name in patient.allowed_doctors():
        status = _ensure_doctor_status(doctor_name)
        active_consultation = Consultation.objects.filter(
            patient=patient,
            doctor_name=doctor_name,
            status__in=[Consultation.STATUS_ACTIVE, Consultation.STATUS_ESCALATED],
        ).first()
        doctors.append({
            'name': doctor_name,
            'display_name': status.display_name or doctor_name,
            'is_available': status.is_available,
            'consultation': active_consultation,
        })

    return {
        'data': _patient_table([patient]),
        'patient': patient,
        'doctors': doctors,
        'consultations': patient.consultations.all(),
        'message': message,
    }


def _chatbot_reply(patient_message, consultation):
    text = patient_message.lower()
    patient = consultation.patient

    emergency_terms = ['emergency', 'chest pain', 'breathing', 'unconscious', 'bleeding']
    if any(term in text for term in emergency_terms):
        consultation.status = Consultation.STATUS_ESCALATED
        consultation.save(update_fields=['status', 'updated_at'])
        return (
            'Your message may describe an urgent issue. Please contact emergency '
            'services or visit the nearest hospital immediately. I have marked '
            'this consultation for doctor review.'
        )

    if any(term in text for term in ['appointment', 'booking', 'booked', 'schedule', 'status']):
        return (
            'Your consultation with {} is currently {}. The doctor will review '
            'this chat when available.'.format(
                _doctor_display_name(consultation.doctor_name),
                consultation.get_status_display().lower(),
            )
        )

    if any(term in text for term in ['prescription', 'medicine', 'medication', 'tablet', 'dose']):
        return (
            'I cannot create or change prescriptions. Please wait for the doctor '
            'to confirm medicines and dosage. Keep taking only previously '
            'prescribed medication unless a clinician advises otherwise.'
        )

    if any(term in text for term in ['report', 'record', 'blockchain', 'hash', 'medical']):
        return (
            'Your personal health details remain stored off-chain in the system, '
            'while the blockchain hash is used for integrity verification. Your '
            'current record hash is {}.'.format(patient.blockchain_hash)
        )

    if any(term in text for term in ['fever', 'cold', 'cough', 'pain', 'headache', 'diet']):
        return (
            'For general symptoms, rest, drink fluids, and monitor changes. This '
            'guidance is not a diagnosis. If symptoms worsen, become severe, or '
            'continue, please seek direct medical care.'
        )

    return (
        '{} is unavailable right now. I have recorded your message in this '
        'consultation, and the doctor can review and reply from the hospital '
        'dashboard.'.format(_doctor_display_name(consultation.doctor_name))
    )


def PatientLogin(request):
    if request.method == 'POST':
        pid = request.POST.get('t1', '').strip()
        patient = PatientRecord.objects.filter(patient_id=pid).first()
        if not patient:
            return render(request, 'Patient.html', {'data': 'Invalid patient id'})

        request.session['patient_id'] = patient.patient_id
        return render(request, 'ViewData.html', _patient_dashboard_context(patient))

    return redirect('Patient')


def HospitalLogin(request):
    if request.method == 'POST':
        username = request.POST.get('t1', '').strip()
        password = request.POST.get('t2', '').strip()

        if (
            username == 'Hospital1' and password == 'Hospital1'
            or username == 'Hospital2' and password == 'Hospital2'
        ):
            request.session['doctor_name'] = username
            _ensure_doctor_status(username)
            with open('session.txt', 'w') as file:
                file.write(username)
            return redirect('HospitalDashboard')

        context = {'data': 'login failed'}
        return render(request, 'Hospital.html', context)

    return redirect('Hospital')


def HospitalDashboard(request):
    doctor_name = request.session.get('doctor_name')
    if not doctor_name:
        return redirect('Hospital')

    status = _ensure_doctor_status(doctor_name)
    consultations = Consultation.objects.filter(doctor_name=doctor_name)
    bot_message_count = ChatMessage.objects.filter(
        consultation__doctor_name=doctor_name,
        is_automatic=True,
        reviewed_by_doctor=False,
    ).count()
    context = {
        'data': 'welcome {}'.format(doctor_name),
        'doctor_name': doctor_name,
        'status': status,
        'consultations': consultations,
        'bot_message_count': bot_message_count,
    }
    return render(request, 'HospitalScreen.html', context)


def UpdateDoctorAvailability(request):
    doctor_name = request.session.get('doctor_name')
    if not doctor_name:
        return redirect('Hospital')

    if request.method == 'POST':
        status = _ensure_doctor_status(doctor_name)
        status.is_available = request.POST.get('is_available') == 'on'
        status.save()

    return redirect('HospitalDashboard')


def updateRevenue(value):
    PatientRecord.objects.filter(patient_id=value).update(revenue=F('revenue') + 0.5)


def PatientDataAccess(request):
    if request.method == 'POST':
        search = request.POST.get('t1', '').strip()
        user = request.session.get('doctor_name', '')
        if not user:
            try:
                with open('session.txt', 'r') as file:
                    user = file.read().strip()
            except FileNotFoundError:
                user = ''

        records = PatientRecord.objects.filter(problem_desc__icontains=search)
        allowed_records = []
        for patient in records:
            if user in patient.allowed_doctors():
                patient.revenue += 0.5
                patient.save(update_fields=['revenue'])
                allowed_records.append(patient)

        context = {'data': _patient_table(allowed_records, include_private=False)}
        return render(request, 'ViewAccessData.html', context)

    return redirect('AccessData')


def CreateProfileData(request):
    if request.method == 'POST':
        name = request.POST.get('t1', '').strip()
        age = request.POST.get('t2', '').strip()
        problem = request.POST.get('t3', '').strip()
        access_list = request.POST.getlist('t4')
        gender = request.POST.get('t5', '').strip()
        contact = request.POST.get('t6', '').strip()
        address = request.POST.get('t7', '').strip()
        access = ' '.join(access_list).strip()
        patient_id = _next_patient_id()
        current_time = timezone.now()

        blockchain = Blockchain()
        transaction = {
            'Patient_id': str(patient_id),
            'patient_name': name,
            'age': age,
            'problem_desc': problem,
            'profile_date': current_time.strftime('%Y-%m-%d %H:%M:%S'),
            'access_data': access,
            'gender': gender,
        }
        blockchain.add_new_transaction(transaction)
        hash_code = blockchain.mine()

        PatientRecord.objects.create(
            patient_id=patient_id,
            patient_name=name,
            age=int(age),
            problem_desc=problem,
            profile_date=current_time,
            access_data=access,
            gender=gender,
            contact_no=contact,
            address=address,
            blockchain_hash=hash_code,
            revenue=0,
        )

        for doctor_name in access_list:
            _ensure_doctor_status(doctor_name)

        context = {'data': 'Profile Creation Process Completed. Your Patient ID : {}'.format(patient_id)}
        return render(request, 'CreateProfile.html', context)

    return redirect('CreateProfile')


def StartConsultation(request, patient_id, doctor_name):
    patient = get_object_or_404(PatientRecord, patient_id=patient_id)
    if doctor_name not in patient.allowed_doctors():
        raise Http404('Doctor does not have access to this patient record.')

    consultation = Consultation.objects.filter(
        patient=patient,
        doctor_name=doctor_name,
        status__in=[Consultation.STATUS_ACTIVE, Consultation.STATUS_ESCALATED],
    ).first()
    if not consultation:
        consultation = Consultation.objects.create(
            patient=patient,
            doctor_name=doctor_name,
            reason=patient.problem_desc[:255],
        )

    request.session['patient_id'] = patient.patient_id
    return redirect('PatientConsultation', consultation_id=consultation.id)


def PatientConsultation(request, consultation_id):
    consultation = get_object_or_404(Consultation, id=consultation_id)
    patient_id = request.session.get('patient_id')
    if not patient_id:
        return redirect('Patient')
    if consultation.patient.patient_id != patient_id:
        raise Http404('Consultation not found.')

    doctor_status = _ensure_doctor_status(consultation.doctor_name)

    if request.method == 'POST':
        message = request.POST.get('message', '').strip()
        if message:
            ChatMessage.objects.create(
                consultation=consultation,
                sender_role=ChatMessage.SENDER_PATIENT,
                sender_name=consultation.patient.patient_name,
                message=message,
            )
            if not doctor_status.is_available:
                ChatMessage.objects.create(
                    consultation=consultation,
                    sender_role=ChatMessage.SENDER_BOT,
                    sender_name='Auto Reply Chatbot',
                    message=_chatbot_reply(message, consultation),
                    is_automatic=True,
                )
            consultation.save()
        return redirect('PatientConsultation', consultation_id=consultation.id)

    context = {
        'consultation': consultation,
        'messages': consultation.messages.all(),
        'doctor_status': doctor_status,
        'patient_view': True,
    }
    return render(request, 'ConsultationChat.html', context)


def DoctorConsultationDetail(request, consultation_id):
    doctor_name = request.session.get('doctor_name')
    if not doctor_name:
        return redirect('Hospital')

    consultation = get_object_or_404(Consultation, id=consultation_id, doctor_name=doctor_name)

    if request.method == 'POST':
        action = request.POST.get('action', 'reply')
        if action == 'reply':
            message = request.POST.get('message', '').strip()
            if message:
                ChatMessage.objects.create(
                    consultation=consultation,
                    sender_role=ChatMessage.SENDER_DOCTOR,
                    sender_name=doctor_name,
                    message=message,
                    reviewed_by_doctor=True,
                )
                ChatMessage.objects.filter(
                    consultation=consultation,
                    is_automatic=True,
                ).update(reviewed_by_doctor=True)
        elif action == 'review':
            ChatMessage.objects.filter(
                consultation=consultation,
                is_automatic=True,
            ).update(reviewed_by_doctor=True)
        elif action == 'escalate':
            consultation.status = Consultation.STATUS_ESCALATED
        elif action == 'close':
            consultation.status = Consultation.STATUS_CLOSED

        consultation.save()
        return redirect('DoctorConsultationDetail', consultation_id=consultation.id)

    context = {
        'consultation': consultation,
        'messages': consultation.messages.all(),
        'doctor_status': _ensure_doctor_status(doctor_name),
        'patient_view': False,
    }
    return render(request, 'DoctorChat.html', context)


def ConsultationHistory(request):
    patient_id = request.session.get('patient_id')
    if not patient_id:
        return redirect('Patient')

    patient = get_object_or_404(PatientRecord, patient_id=patient_id)
    return render(request, 'ViewData.html', _patient_dashboard_context(patient))
