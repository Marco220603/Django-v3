from django.http import HttpResponse
from django.template import Template, Context

from django.shortcuts import render
from .forms import ActaServicioForm, EquiposActaInlineFormSet, AccionesActaLineFormSet
import pdfkit 

WKHTML_PATH = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"

# Create your views here.
def create_acta(request):
    #Solo se esta ingresando a la página
    if request.method == 'GET':
        return render(request,'actas/create_acta.html',{
            'form': ActaServicioForm(),
            'equipos': EquiposActaInlineFormSet(),
            'acciones': AccionesActaLineFormSet()
        })
    else: 
        try:
            print(request.POST)
            form = ActaServicioForm(request.POST)
            equipos = EquiposActaInlineFormSet(request.POST)
            acciones = AccionesActaLineFormSet(request.POST)
            
            # Validacion
            if form.is_valid():
                
                new_acta = form.save(commit=False)
                new_acta.save()
                
                equipos = EquiposActaInlineFormSet(request.POST, instance=new_acta)
                acciones = AccionesActaLineFormSet(request.POST, instance=new_acta)
                
                if equipos.is_valid() and acciones.is_valid():
                    equipos.save()
                    acciones.save()
                    
                    firma_cliente_b64 = request.POST.get('firma_cliente_b64')  # 'data:image/png;base64,...' o ''
                    firma_tecnico_b64 = request.POST.get('firma_tecnico_b64') 
                    
                    plantilla_html = r"""
                    <!DOCTYPE html>
                    <html lang="es">
                    <head>
                        <meta charset="utf-8"/>
                        <title>Acta de Servicio Técnico</title>
                        <style>
                            /* Reset y configuración base */
                            * {
                                margin: 0;
                                padding: 0;
                                box-sizing: border-box;
                            }
                            
                            body {
                                font-family: Arial, sans-serif;
                                font-size: 9pt;
                                line-height: 1.2;
                                color: #000;
                                background: white;
                            }
                            
                            /* Contenedor principal */
                            .container {
                                padding: 15px;
                                max-width: 100%;
                            }
                            
                            /* Header principal */
                            .header {
                                text-align: center;
                                font-weight: bold;
                                margin-bottom: 20px;
                                position: relative;
                                border-bottom: 2px solid #000;
                                padding-bottom: 10px;
                            }
                            
                            .header .title {
                                font-size: 14pt;
                                text-transform: uppercase;
                            }
                            
                            .header .numero-acta {
                                position: absolute;
                                right: 0;
                                top: 0;
                                font-size: 10pt;
                            }
                            
                            /* Secciones */
                            .seccion-group {
                                border: 1px solid #000;
                                margin-bottom: 15px;
                                padding: 12px;
                                break-inside: avoid;
                            }
                            
                            .section-title {
                                font-weight: bold;
                                font-size: 10pt;
                                margin-bottom: 8px;
                                background-color: #f5f5f5;
                                padding: 5px;
                                border-left: 4px solid #000;
                            }
                            
                            .subsection-title {
                                font-weight: bold;
                                font-size: 9pt;
                                margin: 10px 0 8px 0;
                                padding: 3px 0;
                                border-bottom: 1px solid #ccc;
                            }
                            
                            /* Tablas */
                            .info-table {
                                width: 100%;
                                border-collapse: collapse;
                                font-size: 8pt;
                            }
                            
                            .info-table td {
                                padding: 3px 5px;
                                vertical-align: top;
                                border-bottom: 1px solid #ddd;
                            }
                            
                            .info-table td:first-child {
                                width: 15%;
                            }
                            
                            .info-table td:nth-child(2) {
                                width: 18%;
                            }
                            
                            .info-table td:nth-child(3) {
                                width: 12%;
                            }
                            
                            .info-table td:nth-child(4) {
                                width: 18%;
                            }
                            
                            .info-table td:nth-child(5) {
                                width: 12%;
                            }
                            
                            .info-table td:nth-child(6) {
                                width: 25%;
                            }
                            
                            /* Etiquetas de campos */
                            .field-label {
                                font-weight: bold;
                            }
                            
                            .field-value {
                                border-bottom: 1px solid #000;
                                min-height: 12px;
                                padding: 2px;
                            }
                            
                            /* Checkboxes */
                            .checkbox-group {
                                display: inline-block;
                                margin-right: 15px;
                                font-size: 8pt;
                            }
                            
                            .checkbox {
                                display: inline-block;
                                width: 10px;
                                height: 10px;
                                border: 1px solid #000;
                                margin-right: 3px;
                                vertical-align: middle;
                            }
                            
                            .checkbox.checked {
                                background-color: #000;
                            }
                            
                            /* Tabla de equipos */
                            .equipment-table {
                                width: 100%;
                                border-collapse: collapse;
                                font-size: 8pt;
                                margin-top: 8px;
                            }
                            
                            .equipment-table th,
                            .equipment-table td {
                                border: 1px solid #000;
                                padding: 4px 2px;
                                text-align: center;
                                vertical-align: middle;
                            }
                            
                            .equipment-table th {
                                background-color: #f5f5f5;
                                font-weight: bold;
                                font-size: 7pt;
                            }
                            
                            .equipment-table td {
                                font-size: 7pt;
                            }
                            
                            /* Anchos específicos para columnas de equipos */
                            .equipment-table th:nth-child(1),
                            .equipment-table td:nth-child(1) { width: 5%; }
                            .equipment-table th:nth-child(2),
                            .equipment-table td:nth-child(2) { width: 5%; }
                            .equipment-table th:nth-child(3),
                            .equipment-table td:nth-child(3) { width: 20%; }
                            .equipment-table th:nth-child(4),
                            .equipment-table td:nth-child(4) { width: 12%; }
                            .equipment-table th:nth-child(5),
                            .equipment-table td:nth-child(5) { width: 12%; }
                            .equipment-table th:nth-child(6),
                            .equipment-table td:nth-child(6) { width: 15%; }
                            .equipment-table th:nth-child(7),
                            .equipment-table td:nth-child(7) { width: 15%; }
                            .equipment-table th:nth-child(8),
                            .equipment-table td:nth-child(8) { width: 8%; }
                            .equipment-table th:nth-child(9),
                            .equipment-table td:nth-child(9) { width: 8%; }
                            
                            /* Tabla de materiales */
                            .materials-table {
                                width: 100%;
                                border-collapse: collapse;
                                font-size: 7pt;
                            }
                            
                            .materials-table td {
                                padding: 2px 3px;
                                vertical-align: top;
                                border-bottom: 1px solid #ddd;
                            }
                            
                            /* Tabla de información técnica */
                            .tech-table {
                                width: 100%;
                                border-collapse: collapse;
                                font-size: 8pt;
                            }
                            
                            .tech-table td {
                                padding: 5px;
                                vertical-align: top;
                                border: 1px solid #ddd;
                            }
                            
                            .tech-section {
                                border: 1px solid #000;
                                padding: 8px;
                                margin: 5px 0;
                            }
                            
                            /* Textarea personalizado */
                            .text-area {
                                width: 100%;
                                min-height: 60px;
                                border: 1px solid #000;
                                padding: 5px;
                                font-size: 8pt;
                                background-color: #fafafa;
                            }
                            
                            .text-area-small {
                                width: 100%;
                                min-height: 40px;
                                border: 1px solid #000;
                                padding: 3px;
                                font-size: 7pt;
                                background-color: #fafafa;
                            }
                            
                            /* Sección de conformidad */
                            .conformidad-table {
                                width: 100%;
                                border-collapse: collapse;
                                font-size: 8pt;
                            }
                            
                            .conformidad-table td {
                                padding: 8px;
                                border: 1px solid #000;
                                vertical-align: top;
                            }
                            
                            .satisfaccion-table {
                                width: 100%;
                                border-collapse: collapse;
                                font-size: 8pt;
                                margin-top: 10px;
                            }
                            
                            .satisfaccion-table th,
                            .satisfaccion-table td {
                                border: 1px solid #000;
                                padding: 5px;
                                text-align: center;
                            }
                            
                            .satisfaccion-table th {
                                background-color: #f5f5f5;
                                font-weight: bold;
                            }
                            
                            /* Preguntas de satisfacción */
                            .pregunta-satisfaccion {
                                margin: 10px 0;
                                padding: 5px 0;
                                border-bottom: 1px dotted #ccc;
                            }
                            
                            .respuesta-box {
                                display: inline-block;
                                width: 40px;
                                height: 20px;
                                border: 1px solid #000;
                                text-align: center;
                                margin: 0 5px;
                                vertical-align: middle;
                            }
                            
                            /* Sección de firmas */
                            .firmas-container {
                                display: table;
                                width: 100%;
                                margin-top: 20px;
                            }
                            
                            .firma-box {
                                display: table-cell;
                                width: 45%;
                                border: 1px solid #000;
                                padding: 15px;
                                text-align: center;
                                vertical-align: top;
                                margin: 0 2.5%;
                            }
                            
                            .firma-title {
                                font-weight: bold;
                                font-size: 9pt;
                                margin-bottom: 10px;
                            }
                            
                            .firma-field {
                                margin: 8px 0;
                                text-align: left;
                            }
                            
                            .firma-line {
                                border-bottom: 1px solid #000;
                                min-height: 20px;
                                margin: 5px 0;
                                display: inline-block;
                                width: 100%;
                            }
                            
                            .firma-image-area {
                                border: 1px solid #ccc;
                                min-height: 60px;
                                margin: 10px 0;
                                text-align: center;
                                padding: 5px;
                            }
                            
                            .firma-image-area img {
                                max-width: 100%;
                                max-height: 50px;
                            }
                            
                            /* Negación de firma */
                            .negacion-firma {
                                margin-top: 15px;
                                padding: 10px;
                                border: 1px solid #000;
                            }
                            
                            /* Disclaimer final */
                            .disclaimer {
                                margin-top: 20px;
                                padding: 15px;
                                border: 2px solid #000;
                                background-color: #f9f9f9;
                                font-size: 8pt;
                                text-align: justify;
                                font-weight: bold;
                            }
                            
                            /* Estilos específicos para celdas de información del cliente */
                            .cliente-info .info-table td {
                                border-right: 1px solid #ddd;
                            }
                            
                            .cliente-info .info-table td:last-child {
                                border-right: none;
                            }
                            
                            /* Celda especial para opciones complejas */
                            .complex-options {
                                border: 1px solid #ccc;
                                padding: 8px;
                                background-color: #fafafa;
                            }
                            
                            /* Utilidades */
                            .text-center {
                                text-align: center;
                            }
                            
                            .text-right {
                                text-align: right;
                            }
                            
                            .bold {
                                font-weight: bold;
                            }
                            
                            /* Ajustes para wkhtmltopdf */
                            @media print {
                                body {
                                    -webkit-print-color-adjust: exact;
                                }
                                
                                .container {
                                    padding: 10px;
                                }
                                
                                .seccion-group {
                                    margin-bottom: 10px;
                                    break-inside: avoid;
                                }
                                
                                .firmas-container {
                                    break-inside: avoid;
                                }
                            }
                        </style>
                    </head>
                    <body>
                        <div class="container">
                            <!-- Header -->
                            <div class="header">
                                <div class="title">Acta de Servicio Técnico</div>
                                <div class="numero-acta"><span class="bold">Nº</span> {{ acta.numero_acta }}</div>
                            </div>

                            <!-- Sección I: Información de la Orden -->
                            <div class="seccion-group">
                                <div class="section-title">I. INFORMACIÓN DE LA ORDEN</div>
                                <table class="info-table">
                                    <tr>
                                        <td class="field-label">Fecha:</td>
                                        <td class="field-value">{{ acta.fecha_acta|date:"Y-m-d" }}</td>
                                        <td class="field-label">SOT:</td>
                                        <td class="field-value">{{ acta.sot }}</td>
                                        <td class="field-label">Validación:</td>
                                        <td class="field-value">{{ acta.validacion }}</td>
                                    </tr>
                                    <tr>
                                        <td class="field-label">Hora de inicio:</td>
                                        <td class="field-value">{{ acta.hora_inicio }}</td>
                                        <td class="field-label">Nº Cintillo:</td>
                                        <td class="field-value">{{ acta.numero_cintillo }}</td>
                                        <td class="field-label">FAT:</td>
                                        <td class="field-value">{{ acta.fat }}</td>
                                    </tr>
                                    <tr>
                                        <td class="field-label">Hora de término:</td>
                                        <td class="field-value">{{ acta.hora_fin }}</td>
                                        <td class="field-label">Plano:</td>
                                        <td class="field-value">{{ acta.plano }}</td>
                                        <td class="field-label">Nº Borne FAT:</td>
                                        <td class="field-value">{{ acta.numero_borne_fat }}</td>
                                    </tr>
                                </table>
                            </div>

                            <!-- Sección II: Información del Cliente -->
                            <div class="seccion-group cliente-info">
                                <div class="section-title">II. INFORMACIÓN DEL CLIENTE</div>
                                <table class="info-table">
                                    <tr>
                                        <td class="field-label">Razón Social / Nombres y Apellidos:</td>
                                        <td class="field-value">{{ acta.razon_social }}</td>
                                        <td class="field-label">Código de Cliente:</td>
                                        <td class="field-value">{{ acta.cod_cliente }}</td>
                                        <td class="field-label">Teléfono:</td>
                                        <td class="field-value">{{ acta.telefono }}</td>
                                    </tr>
                                    <tr>
                                        <td class="field-label">Dirección:</td>
                                        <td class="field-value">{{ acta.direccion }}</td>
                                        <td class="field-label">Distrito:</td>
                                        <td class="field-value">{{ acta.distrito }}</td>
                                        <td class="field-label">Provincia:</td>
                                        <td class="field-value">{{ acta.provincia }}</td>
                                    </tr>
                                    <tr>
                                        <td class="field-label">Persona que atendió al Personal Técnico:</td>
                                        <td class="complex-options" colspan="2">
                                            <div class="checkbox-group">
                                                {% if acta.titular %}✔{% else %}<span class="checkbox"></span>{% endif %} Titular
                                            </div>
                                            <div class="checkbox-group">
                                                {% if acta.usuario %}✔{% else %}<span class="checkbox"></span>{% endif %} Usuario
                                            </div>
                                            <br>
                                            <div class="checkbox-group">
                                                {% if acta.otros %}✔{% else %}<span class="checkbox"></span>{% endif %} Otros
                                            </div>
                                            <div style="margin-top: 5px;">
                                                <strong>Relación con el titular:</strong> {{ acta.relacion_titular }}
                                            </div>
                                        </td>
                                        <td class="field-label" colspan="2">¿El cliente brinda las facilidades para la instalación?</td>
                                        <td class="complex-options">
                                            <div class="checkbox-group">
                                                {% if acta.cliente_buena_brinda %}✔{% else %}<span class="checkbox"></span>{% endif %} Sí
                                            </div>
                                            <div class="checkbox-group">
                                                {% if acta.cliente_mala_brinda %}✔{% else %}<span class="checkbox"></span>{% endif %} No
                                            </div>
                                        </td>
                                    </tr>
                                </table>
                            </div>

                            <!-- Sección III: Servicio Técnico -->
                            <div class="seccion-group">
                                <div class="section-title">III. SERVICIO TÉCNICO</div>
                                
                                <div class="subsection-title">3.1 PERSONAL TÉCNICO T1/T2 (NOMBRES Y APELLIDOS)</div>
                                <table class="info-table">
                                    <tr>
                                        <td class="field-label">T1 Líder:</td>
                                        <td class="field-value">{{ acta.t1_lider }}</td>
                                        <td class="field-label">T2 Apoyo:</td>
                                        <td class="field-value">{{ acta.t2_apoyo }}</td>
                                        <td class="field-label">T1/T2 Adicional:</td>
                                        <td class="field-value">{{ acta.t_adicional }}</td>
                                    </tr>
                                </table>
                                
                                <div class="subsection-title">3.2 EQUIPOS INSTALADOS (I) O RETIRADOS (R)</div>
                                <table class="equipment-table">
                                    <thead>
                                        <tr>
                                            <th>I</th>
                                            <th>R</th>
                                            <th>Descripción</th>
                                            <th>Marca</th>
                                            <th>Modelo</th>
                                            <th>Serie</th>
                                            <th>MAC/PON</th>
                                            <th>UA</th>
                                            <th>Datos TV</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {% for equipo in equipos %}
                                        <tr>
                                            <td>{% if equipo.label_i %}✔{% else %}&nbsp;{% endif %}</td>
                                            <td>{% if equipo.label_r %}✔{% else %}&nbsp;{% endif %}</td>
                                            <td>{{ equipo.desc }}</td>
                                            <td>{{ equipo.marca }}</td>
                                            <td>{{ equipo.modelo }}</td>
                                            <td>{{ equipo.serie }}</td>
                                            <td>{{ equipo.mac_pon }}</td>
                                            <td>{{ equipo.ua }}</td>
                                            <td>{{ equipo.datos_tv }}</td>
                                        </tr>
                                        {% empty %}
                                        <!-- Filas vacías por defecto -->
                                        <tr><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td></tr>
                                        <tr><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td></tr>
                                        <tr><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td><td>&nbsp;</td></tr>
                                        {% endfor %}
                                    </tbody>
                                </table>
                                
                                <div class="subsection-title">3.3 PLATAFORMA (Aplica para residencias y Claro empresas)</div>
                                <table class="info-table">
                                    <tr>
                                        <td>
                                            <div class="checkbox-group">
                                                {% if acta.HFC %}✔{% else %}<span class="checkbox"></span>{% endif %} HFC
                                            </div>
                                        </td>
                                        <td>
                                            <div class="checkbox-group">
                                                {% if acta.FTTH %}✔{% else %}<span class="checkbox"></span>{% endif %} FTTH
                                            </div>
                                        </td>
                                        <td>
                                            <div class="checkbox-group">
                                                {% if acta.LTE %}✔{% else %}<span class="checkbox"></span>{% endif %} LTE
                                            </div>
                                        </td>
                                        <td>
                                            <div class="checkbox-group">
                                                {% if acta.DTH %}✔{% else %}<span class="checkbox"></span>{% endif %} DTH
                                            </div>
                                        </td>
                                        <td>
                                            <div class="checkbox-group">
                                                {% if acta.Otro %}✔{% else %}<span class="checkbox"></span>{% endif %} Otro: {{ acta.Otro_text }}
                                            </div>
                                        </td>
                                        <td class="field-label">Plan:</td>
                                        <td class="field-value">{{ acta.Plan }}</td>
                                    </tr>
                                </table>
                                
                                <div class="subsection-title">3.4 SERVICIO REALIZADO</div>
                                <table class="info-table">
                                    <tr>
                                        <td>
                                            <div class="checkbox-group">
                                                {% if acta.instalacion %}✔{% else %}<span class="checkbox"></span>{% endif %} Instalación
                                            </div>
                                        </td>
                                        <td>
                                            <div class="checkbox-group">
                                                {% if acta.post_venta %}✔{% else %}<span class="checkbox"></span>{% endif %} Post Venta
                                            </div>
                                        </td>
                                        <td>
                                            <div class="checkbox-group">
                                                {% if acta.mantenimiento_atencionReclamo_Calidad %}✔{% else %}<span class="checkbox"></span>{% endif %} Mantenimiento/Atención reclamo/Calidad
                                            </div>
                                        </td>
                                        <td>
                                            <div class="checkbox-group">
                                                {% if acta.retiro %}✔{% else %}<span class="checkbox"></span>{% endif %} Retiro de equipos
                                            </div>
                                        </td>
                                        <td>
                                            <div class="checkbox-group">
                                                {% if acta.retiro_acometida %}✔{% else %}<span class="checkbox"></span>{% endif %} Retiro de acometida
                                            </div>
                                        </td>
                                    </tr>
                                </table>
                                
                                <div class="subsection-title">3.5 MATERIALES EMPLEADOS</div>
                                <table class="materials-table">
                                    <tr>
                                        <td class="field-label">Coaxial c/mens RG6:</td>
                                        <td class="field-value">{{ acta.Coaxial_c_mens_RG6 }}</td>
                                        <td class="field-label">Conector RJ11:</td>
                                        <td class="field-value">{{ acta.conector_rj11 }}</td>
                                        <td class="field-label">Control remoto:</td>
                                        <td class="field-value">{{ acta.control_remoto }}</td>
                                        <td class="field-label">Cable Fibra Drop:</td>
                                        <td>
                                            <div class="checkbox-group">{% if acta.cable_fibra_drop == '50M' %}✔{% else %}<span class="checkbox"></span>{% endif %} 50M</div>
                                            <div class="checkbox-group">{% if acta.cable_fibra_drop == '80M' %}✔{% else %}<span class="checkbox"></span>{% endif %} 80M</div>
                                            <div class="checkbox-group">{% if acta.cable_fibra_drop == '100M' %}✔{% else %}<span class="checkbox"></span>{% endif %} 100M</div>
                                            <div class="checkbox-group">{% if acta.cable_fibra_drop == '150M' %}✔{% else %}<span class="checkbox"></span>{% endif %} 150M</div>
                                        </td>
                                    </tr>
                                    <tr>
                                        <td class="field-label">Coaxial s/mens RG6:</td>
                                        <td class="field-value">{{ acta.Coaxial_s_mens_RG6 }}</td>
                                        <td class="field-label">Conector RJ45:</td>
                                        <td class="field-value">{{ acta.conector_rj45 }}</td>
                                        <td class="field-label">Cable HDMI:</td>
                                        <td class="field-value">{{ acta.cable_hdmi }}</td>
                                        <td class="field-label">Divisor:</td>
                                        <td>
                                            <div class="checkbox-group">{% if acta.divisor == '2v' %}✔{% else %}<span class="checkbox"></span>{% endif %} 2V</div>
                                            <div class="checkbox-group">{% if acta.divisor == '3v' %}✔{% else %}<span class="checkbox"></span>{% endif %} 3V</div>
                                            <div class="checkbox-group">{% if acta.divisor == '4V' %}✔{% else %}<span class="checkbox"></span>{% endif %} 4V</div>
                                        </td>
                                    </tr>
                                    <tr>
                                        <td class="field-label">Cable telefónico:</td>
                                        <td class="field-value">{{ acta.cable_telefonico }}</td>
                                        <td class="field-label">Conector RG6:</td>
                                        <td class="field-value">{{ acta.conector_rg6 }}</td>
                                        <td class="field-label">Roseta Telef.:</td>
                                        <td class="field-value">{{ acta.roseta_telef }}</td>
                                        <td class="field-label">Otros:</td>
                                        <td class="field-value">{{ acta.otros_material }}</td>
                                    </tr>
                                    <tr>
                                        <td class="field-label">Cable UTP:</td>
                                        <td class="field-value">{{ acta.cable_utp }}</td>
                                        <td class="field-label">Conector OPT:</td>
                                        <td class="field-value">{{ acta.conector_opt }}</td>
                                        <td class="field-label">Roseta Óptica:</td>
                                        <td class="field-value">{{ acta.roseta_optica }}</td>
                                        <td class="field-label">Grapas de pared:</td>
                                        <td class="field-value">{{ acta.grapas_pared }}</td>
                                    </tr>
                                    <tr>
                                        <td class="field-label">Cable SC/APC:</td>
                                        <td class="field-value">{{ acta.cable_sc_APC }}</td>
                                        <td class="field-label">Anclaje P:</td>
                                        <td class="field-value">{{ acta.anclaje_p }}</td>
                                        <td class="field-label">Chapa Q:</td>
                                        <td class="field-value">{{ acta.chapa_q }}</td>
                                    </tr>
                                    <tr>
                                        <td class="field-label">Cinta aislante:</td>
                                        <td class="field-value">{{ acta.cinta_aislante }}</td>
                                        <td class="field-label">Cinta doble contacto:</td>
                                        <td class="field-value">{{ acta.cinta_doble_contacto }}</td>
                                        <td class="field-label">Alcohol isopropílico:</td>
                                        <td class="field-value">{{ acta.alcohol_isopropilico }}</td>
                                        <td class="field-label">Paños secos:</td>
                                        <td class="field-value">{{ acta.panos_secos }}</td>
                                    </tr>
                                </table>
                            </div>

                            <!-- Sección IV: Información Técnica -->
                            <div class="seccion-group">
                                <div class="section-title">IV. INFORMACIÓN TÉCNICA</div>
                                <table class="tech-table">
                                    <tr>
                                        <td class="tech-section">
                                            <div class="subsection-title">1. NIVELES</div>
                                            <table class="info-table">
                                                <tr>
                                                    <td class="field-label">Down Stream/Rx ONT:</td>
                                                    <td class="field-value">{{ acta.down_stream_rx_ont }}</td>
                                                </tr>
                                                <tr>
                                                    <td class="field-label">Up Stream/Tx ONT:</td>
                                                    <td class="field-value">{{ acta.up_stream_tx_ont }}</td>
                                                </tr>
                                                <tr>
                                                    <td class="field-label">SINR</td>
                                                    <td class="field-value">{{ acta.sinr }}</td>
                                                </tr>
                                                <tr>
                                                    <td class="field-label">RSRP</td>
                                                    <td class="field-value">{{ acta.rsrp }}</td>
                                                </tr>
                                            </table>
                                        </td>
                                        <td class="tech-section">
                                            <div class="subsection-title">2. SVA</div>
                                            <table class="info-table">
                                                <tr>
                                                    <td class="field-label">Hunting:</td>
                                                    <td class="field-value">{{ acta.hunting }}</td>
                                                </tr>
                                                <tr>
                                                    <td class="field-label">Central virtual:</td>
                                                    <td class="field-value">{{ acta.central_virtual }}</td>
                                                </tr>
                                                <tr>
                                                    <td class="field-label">IP Fija:</td>
                                                    <td class="field-value">{{ acta.ip_fija }}</td>
                                                </tr>
                                                <tr>
                                                    <td class="field-label">Port Forwarding:</td>
                                                    <td class="field-value">{{ acta.post_forwarding }}</td>
                                                </tr>
                                                <tr>
                                                    <td class="field-label">IP:</td>
                                                    <td class="field-value">{{ acta.ip_text }}</td>
                                                </tr>
                                            </table>
                                        </td>
                                        <td class="tech-section">
                                            <div class="subsection-title">3. WIFI</div>
                                            <table class="info-table">
                                                <tr>
                                                    <td class="field-label">SSID_2_4_GHZ:</td>
                                                    <td class="field-value">{{ acta.SSID_2_4_GHZ }}</td>
                                                </tr>
                                                <tr>
                                                    <td class="field-label">SSID_5_GHZ:</td>
                                                    <td class="field-value">{{ acta.SSID_5_GHZ }}</td>
                                                </tr>
                                            </table>
                                        </td>
                                    </tr>
                                </table>
                            </div>

                            <!-- Sección V: Mantenimiento/Reclamo -->
                            <div class="seccion-group">
                                <div class="section-title">V. LLENAR SOLO EN CASO DE MANTENIMIENTO / RECLAMO POR CALIDAD (OBLIGATORIO)</div>
                                
                                <div class="subsection-title">5.1 INCONVENIENTE</div>
                                <div class="text-area">{{ acta.incoveniente_texto|default:"" }}</div>
                                
                                <table class="info-table" style="margin-top: 10px;">
                                    <tr>
                                        <td style="width: 50%;">
                                            <div class="subsection-title">5.2 ACCIONES REALIZADAS PARA ATENDER EL INCONVENIENTE</div>
                                            <table class="equipment-table">
                                                <thead>
                                                    <tr>
                                                        <th>Código</th>
                                                        <th>Acciones</th>
                                                    </tr>
                                                </thead>
                                                <tbody>
                                                    {% for accion in acciones %}
                                                    <tr>
                                                        <td>{{ accion.codigo }}</td>
                                                        <td>{{ accion.acciones_text }}</td>
                                                    </tr>
                                                    {% empty %}
                                                    <tr><td>&nbsp;</td><td>&nbsp;</td></tr>
                                                    <tr><td>&nbsp;</td><td>&nbsp;</td></tr>
                                                    <tr><td>&nbsp;</td><td>&nbsp;</td></tr>
                                                    {% endfor %}
                                                </tbody>
                                            </table>
                                        </td>
                                        <td style="width: 50%; vertical-align: top;">
                                            <div class="subsection-title">5.3 ¿EL INCONVENIENTE SE PUDO SOLUCIONAR?</div>
                                            <div style="margin: 10px 0;">
                                                <div class="checkbox-group">
                                                    {% if acta.incoveniente_solucionado == 'SI' %}✔{% else %}<span class="checkbox"></span>{% endif %} Sí
                                                </div>
                                                <div class="checkbox-group">
                                                    {% if acta.incoveniente_solucionado == 'NO' %}✔{% else %}<span class="checkbox"></span>{% endif %} No
                                                </div>
                                            </div>
                                            <div class="field-label" style="margin-top: 15px;">
                                                Indicar por qué NO se pudo solucionar y si se debe a causas ajenas a CLARO:
                                            </div>
                                            <div class="text-area-small">{{ acta.indicar_porque|default:"" }}</div>
                                        </td>
                                    </tr>
                                </table>
                            </div>

                            <!-- Sección VI: Comentarios y Observaciones -->
                            <div class="seccion-group">
                                <div class="section-title">VI. COMENTARIOS Y OBSERVACIONES DEL SERVICIO (LLENADO POR EL PERSONAL TÉCNICO)</div>
                                <div class="text-area">{{ acta.comentarios_texto|default:"" }}</div>
                            </div>

                            <!-- Sección VII: Conformidad del Servicio -->
                            <div class="seccion-group">
                                <div class="section-title">VII. CONFORMIDAD DEL SERVICIO</div>
                                
                                <table class="conformidad-table">
                                    <tr>
                                        <td style="width: 70%;" class="field-label">1. ¿Está conforme con el servicio realizado?</td>
                                        <td style="width: 30%;">
                                            <div class="checkbox-group">
                                                {% if acta.conforme_servicio == 'SI' %}✔{% else %}<span class="checkbox"></span>{% endif %} SÍ
                                            </div>
                                            <div class="checkbox-group">
                                                {% if acta.conforme_servicio == 'NO' %}✔{% else %}<span class="checkbox"></span>{% endif %} NO
                                            </div>
                                        </td>
                                    </tr>
                                    <tr>
                                        <td colspan="2">
                                            <div class="field-label" style="margin-top: 10px; margin-bottom: 5px;">
                                                2. Observaciones del Cliente:
                                            </div>
                                            <div class="text-area-small">{{ acta.observaciones_cliente|default:"" }}</div>
                                        </td>
                                    </tr>
                                </table>

                                <div class="subsection-title">3. PREGUNTAS DE SATISFACCIÓN</div>
                                
                                <div style="margin-bottom: 15px;">
                                    <div class="field-label">Por favor indicar el valor de su respuesta del 1 al 10, donde:</div>
                                    <table class="satisfaccion-table">
                                        <thead>
                                            <tr>
                                                <th style="width: 33.33%;">Del 1 al 5</th>
                                                <th style="width: 33.33%;">Del 6 al 8</th>
                                                <th style="width: 33.33%;">Del 9 al 10</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            <tr>
                                                <td>Mala experiencia</td>
                                                <td>Regular experiencia</td>
                                                <td>Buena experiencia</td>
                                            </tr>
                                        </tbody>
                                    </table>
                                </div>

                                <div class="pregunta-satisfaccion">
                                    <div class="field-label">1. ¿Qué tan satisfecho se encuentra usted con su experiencia del servicio de instalación?</div>
                                    <div style="margin-top: 5px;">
                                        Rpta: <span class="respuesta-box">{{ acta.pregunta_1|default:"" }}</span> Pts
                                    </div>
                                </div>

                                <div class="pregunta-satisfaccion">
                                    <div class="field-label">2. En base a esta experiencia, ¿Qué tan probable es que se dirija usted a Claro para solicitar un futuro trabajo de servicios de otros productos?</div>
                                    <div style="margin-top: 5px;">
                                        Rpta: <span class="respuesta-box">{{ acta.pregunta_2|default:"" }}</span> Pts
                                    </div>
                                </div>

                                <div class="pregunta-satisfaccion">
                                    <div class="field-label">3. ¿Qué tan probable sería que usted recomendase a Claro a otra persona para que también adquiera servicios de los productos Claro?</div>
                                    <div style="margin-top: 5px;">
                                        Rpta: <span class="respuesta-box">{{ acta.pregunta_3|default:"" }}</span> Pts
                                    </div>
                                </div>
                            </div>

                            <!-- Sección VIII: Firmas -->
                            <div class="seccion-group">
                                <div class="section-title">VIII. FIRMAS</div>
                                
                                <div class="firmas-container">
                                    <div class="firma-box">
                                        <div class="firma-title">TÉCNICO</div>
                                        <div class="firma-field">
                                            <span class="field-label">Nombre:</span><br>
                                            <div class="firma-line">{{ acta.nombre_tecnico|default:"" }}</div>
                                        </div>
                                        <div class="firma-field">
                                            <span class="field-label">DNI:</span><br>
                                            <div class="firma-line">{{ acta.dni_tecnico|default:"" }}</div>
                                        </div>
                                        <div class="firma-field">
                                            <span class="field-label">Firma:</span>
                                            <div class="firma-image-area">
                                                {% if firma_tecnico_b64 %}
                                                    <img src="{{ firma_tecnico_b64 }}" alt="Firma del Técnico">
                                                {% else %}
                                                    &nbsp;
                                                {% endif %}
                                            </div>
                                        </div>
                                    </div>
                                    
                                    <div class="firma-box">
                                        <div class="firma-title">CLIENTE</div>
                                        <div class="firma-field">
                                            <span class="field-label">Nombre:</span><br>
                                            <div class="firma-line">{{ acta.nombre_cliente|default:"" }}</div>
                                        </div>
                                        <div class="firma-field">
                                            <span class="field-label">DNI:</span><br>
                                            <div class="firma-line">{{ acta.dni_cliente|default:"" }}</div>
                                        </div>
                                        <div class="firma-field">
                                            <span class="field-label">Firma:</span>
                                            <div class="firma-image-area">
                                                {% if firma_cliente_b64 %}
                                                    <img src="{{ firma_cliente_b64 }}" alt="Firma del Cliente">
                                                {% else %}
                                                    &nbsp;
                                                {% endif %}
                                            </div>
                                        </div>
                                    </div>
                                </div>

                                <!-- Negación de firma -->
                                <div class="negacion-firma">
                                    <table style="width: 100%; border: none;">
                                        <tr>
                                            <td style="width: 5%; border: none; padding: 0; vertical-align: top;">
                                                <div class="checkbox-group">
                                                    {% if acta.el_cliente_nego_acta %}✔{% else %}<span class="checkbox"></span>{% endif %}
                                                </div>
                                            </td>
                                            <td style="width: 35%; border: none; padding: 0 10px; vertical-align: top;">
                                                <span class="field-label">EL CLIENTE SE NEGÓ A FIRMAR EL ACTA DE CONFORMIDAD</span>
                                            </td>
                                            <td style="width: 10%; border: none; padding: 0; vertical-align: top;">
                                                <span class="field-label">Motivo:</span>
                                            </td>
                                            <td style="width: 50%; border: none; padding: 0; vertical-align: top;">
                                                <div class="text-area-small">{{ acta.motivo_texto|default:"" }}</div>
                                            </td>
                                        </tr>
                                    </table>
                                </div>
                            </div>

                            <!-- Disclaimer legal -->
                            <div class="disclaimer">
                                Claro no es responsable por fallas, daños o desperfectos en los dispositivos y/o equipos propiedad del cliente (Televisor, Teléfono, Computadora, Reproductores de video, consolas de video juegos, entre otros), derivados por manipulación por parte del cliente o terceros o en los casos en que el cliente no hubiese estado en la diligencia debida en su custodia y mantenimiento.
                            </div>

                        </div>
                    </body>
                    </html>
                    """
                    html_rendered = Template(plantilla_html).render(Context({'acta': new_acta, 'equipos': new_acta.equipos.all(), 'acciones': new_acta.acciones.all(), 'firma_cliente_b64': firma_cliente_b64,
                    'firma_tecnico_b64': firma_tecnico_b64,}))
                    
                    # Convertir a PDF
                    pdf_bytes = html_to_pdf_bytes_wkhtml(html_rendered)
                    if not pdf_bytes:
                        return render(request, 'actas/create_acta.html', {
                            'form': ActaServicioForm(),
                            'error': 'No se pudo generar el PDF (WeasyPrint). Revisa el HTML/CSS de la plantilla.'
                        })
                    # DESCARGA AUTOMÁTICA (sin previsualización)
                    response = HttpResponse(pdf_bytes,content_type='application/pdf')
                    response['Content-Disposition'] = f'attachment; filename="acta_{new_acta.pk}.pdf"'
                    return response
                else:
                     # Errores en el formset (tabla equipos)
                    campos_con_error = []
                    for f in equipos:
                        for c in f.errors.keys():
                            campos_con_error.append(c)
                    mensaje_error = "Hay errores en la tabla de equipos: " + ", ".join(set(campos_con_error)) if campos_con_error else "Hay errores en la tabla de equipos."
                    return render(request, 'actas/create_acta.html', {
                        'form': form,                 # mantenemos datos del acta ingresados
                        'equipos': equipos,           # formset con errores para que el usuario corrija
                        'error': mensaje_error,
                        'acciones': acciones,
                    })
            # Error en la validacion, los campos no fueron completados
            else:
                campos_con_error = [form.fields[c].label or c for c in form.errors.keys()]
                mensaje_error = "Hay un error en los campos siguientes: " + ", ".join(campos_con_error)
                return render(request,'actas/create_acta.html',{
                    'form': form,
                    'equipos': equipos,
                    'error': mensaje_error,
                    'acciones': acciones
                } )
        except ValueError as e:
            return render(request,'actas/create_acta.html',{
                'form': form,
                'equipos': equipos,
                'error': f"Hay un error en el Sistema {str(e)}",
                'acciones': acciones,
            })

# Helper: HTML -> PDF (bytes)
def html_to_pdf_bytes_wkhtml(html: str) -> bytes | None:
    try:
        config = pdfkit.configuration(wkhtmltopdf=WKHTML_PATH)
        options = {
            'encoding': 'UTF-8',
            'page-size': 'A4',
            'margin-top': '10mm',
            'margin-right': '10mm',
            'margin-bottom': '10mm',
            'margin-left': '10mm',
            'print-media-type': None
        }
        return pdfkit.from_string(html, False, options=options, configuration=config)
    except Exception:
        return None