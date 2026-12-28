# توثيق Kubernetes وGitOps



## 1. نظرة عامة على المشروع



يشرح هذا الملف كيفية نشر تطبيق تقييم السيارات باستخدام Kubernetes، وكيفية إدارة موارد التطبيق باستخدام Argo CD وفق منهجية GitOps.



تم تنفيذ النشر محلياً باستخدام Minikube، وربط Argo CD بمستودع المشروع على GitHub.



## 2. بيئة Kubernetes



تم استخدام الأدوات والإعدادات التالية:



- Kubernetes: Minikube

- بيئة تشغيل الحاويات: Docker

- طريقة تشغيل Minikube: Docker Driver

- عدد المعالجات: 2 CPUs

- الذاكرة: 4096 MB

- مساحة العمل: default Namespace



أمر تشغيل Minikube:



```powershell

minikube start --driver=docker --cpus=2 --memory=4096

```



للتحقق من حالة الـ Cluster:



```powershell

kubectl get nodes

kubectl get pods -n kube-system

```



## 3. ملفات Kubernetes



توجد ملفات إعداد Kubernetes داخل مجلد `k8s`، وتشمل:



- `deployment.yaml`: يحدد طريقة تشغيل التطبيق وعدد النسخ وصورة Docker وفحوصات الصحة.

- `service.yaml`: يتيح الوصول إلى التطبيق من خلال NodePort.

- `kustomization.yaml`: يجمع ملفات الموارد لتطبيقها باستخدام Kustomize.



### إعدادات Deployment



- الاسم: car-evaluation-api

- عدد النسخ: 1

- صورة Docker: ghcr.io/rbawaneh71-debug/mlops_project:a75d9cb

- منفذ التطبيق: 8000

- فحص الجاهزية: /health

- فحص التشغيل: /health

- طلب المعالج: 100m

- طلب الذاكرة: 256Mi

- الحد الأعلى للمعالج: 500m

- الحد الأعلى للذاكرة: 512Mi



### إعدادات Service



- الاسم: car-evaluation-service

- النوع: NodePort

- المنفذ: 8000

- المنفذ المستهدف: 8000

- NodePort: 30080



## 4. نشر التطبيق



تم استخدام Kustomize لنشر موارد Kubernetes:



```powershell

kubectl apply -k .\k8s

```



للتحقق من الموارد:



```powershell

kubectl get deployments

kubectl get services

kubectl get pods

```



## 5. اختبار واجهة API



تم استخدام Port Forwarding للوصول إلى التطبيق محلياً:



```powershell

kubectl port-forward service/car-evaluation-service 8000:8000

```



اختبار الصحة:



```powershell

Invoke-RestMethod http://localhost:8000/health

```



اختبار التنبؤ:



```powershell

$body = @{

    buying = "low"

    maint = "low"

    doors = "4"

    persons = "more"

    lug_boot = "big"

    safety = "high"

} | ConvertTo-Json



Invoke-RestMethod -Uri http://localhost:8000/predict -Method Post -ContentType "application/json" -Body $body

```



نتيجة الاختبار:



- التنبؤ: vgood

- نسبة الثقة: 0.915



## 6. تثبيت Argo CD



تم إنشاء مساحة خاصة بـ Argo CD:



```powershell

kubectl create namespace argocd

```



ثم تثبيت Argo CD:



```powershell

kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

```



للتحقق من تشغيل المكونات:



```powershell

kubectl get pods -n argocd

```



للوصول إلى واجهة Argo CD:



```powershell

kubectl port-forward svc/argocd-server -n argocd 8080:443

```



ثم فتح الرابط:



https://localhost:8080



## 7. إعداد تطبيق Argo CD



تم إنشاء التطبيق بالإعدادات التالية:



| الإعداد | القيمة |

|---|---|

| اسم التطبيق | car-evaluation-gitops |

| المشروع | default |

| مستودع GitHub | https://github.com/rbawaneh71-debug/Mlops_project.git |

| الفرع | student2/evaluation-guardrails |

| مسار الملفات | k8s |

| Cluster | https://kubernetes.default.svc |

| Namespace | default |

| سياسة المزامنة | Manual |

| Prune | Disabled |

| Delete | Disabled |



تم ربط المستودع باستخدام HTTPS.



## 8. مزامنة GitOps



تم إعداد Argo CD لمتابعة ملفات Kubernetes الموجودة في مستودع GitHub.



تم تنفيذ المزامنة اليدوية بعد مراجعة التغييرات المقترحة.



النتيجة النهائية:



- Sync Status: Synced

- Health Status: Healthy

- Deployment: Healthy

- Service: Healthy

- حالة Pod: Running (1/1)



أمر التحقق:



```powershell

kubectl get application car-evaluation-gitops -n argocd

```



## 9. المهام التي تم إنجازها



- إنشاء وتشغيل Minikube Cluster.

- إعداد Kubernetes Deployment.

- إعداد Kubernetes Service.

- تنظيم الموارد باستخدام Kustomize.

- نشر التطبيق داخل Kubernetes.

- اختبار Health Endpoint.

- اختبار Prediction Endpoint.

- تثبيت Argo CD.

- ربط Argo CD بمستودع GitHub.

- إنشاء تطبيق Argo CD.

- تنفيذ المزامنة اليدوية بنجاح.

- التحقق من أن التطبيق Synced وHealthy.



## 10. الخلاصة



تم نشر تطبيق تقييم السيارات بنجاح داخل Kubernetes باستخدام Minikube.



كما تم إعداد Argo CD لإدارة موارد Kubernetes اعتماداً على ملفات المشروع الموجودة في GitHub.



أظهرت النتيجة النهائية أن حالة المزامنة Synced وحالة التطبيق Healthy، مما يؤكد نجاح إعداد GitOps والتحقق من موارد التطبيق.





