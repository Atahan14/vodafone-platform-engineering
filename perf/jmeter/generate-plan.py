import xml.etree.ElementTree as ET
from pathlib import Path

root = ET.Element("jmeterTestPlan", version="1.2",
                  properties="5.0", jmeter="5.6.3")
tree = ET.SubElement(root, "hashTree")

def element(parent, tag, gui, name):
    node = ET.SubElement(parent, tag, {
        "guiclass": gui,
        "testclass": tag,
        "testname": name,
        "enabled": "true"
    })
    return node, ET.SubElement(parent, "hashTree")

def prop(node, name, value, tag="stringProp"):
    ET.SubElement(node, tag, name=name).text = str(value)

plan, pt = element(tree, "TestPlan", "TestPlanGui", "Vodafone Benchmark")
prop(plan, "TestPlan.functional_mode", "false", "boolProp")

group, gt = element(pt, "OpenModelThreadGroup",
                    "OpenModelThreadGroupGui", "Arrival Rate")
prop(group, "ThreadGroup.on_sample_error", "continue")
prop(group, "OpenModelThreadGroup.schedule",
     'rate(${__P(rps,5)}/sec) random_arrivals(${__P(duration,120)} sec) rate(${__P(rps,5)}/sec)')

sampler, st = element(gt, "HTTPSamplerProxy",
                      "HttpTestSampleGui", "Order Page")

for key, value in {
    "domain": "web-portal.prod.svc.cluster.local",
    "port": "8080",
    "protocol": "http",
    "path": "/",
    "method": "GET",
    "connect_timeout": "5000",
    "response_timeout": "60000",
    "implementation": "HttpClient4"
}.items():
    prop(sampler, "HTTPSampler." + key, value)

prop(sampler, "HTTPSampler.follow_redirects", "false", "boolProp")
prop(sampler, "HTTPSampler.use_keepalive", "true", "boolProp")

assertion, _ = element(st, "JSR223Assertion",
                       "TestBeanGUI", "Business Success")
prop(assertion, "scriptLanguage", "groovy")
prop(assertion, "cacheKey", "true")
prop(assertion, "script", """
def doc = org.jsoup.Jsoup.parse(prev.getResponseDataAsString())
def rows = doc.select('table tbody tr')
def ok = prev.getResponseCode() == '200' &&
         rows.size() == 10 &&
         rows.first().select('td').first()?.text()?.trim() == 'ORD-1001'
AssertionResult.setFailure(!ok)
if (!ok) AssertionResult.setFailureMessage('Invalid order page')
""")

ET.indent(root)
ET.ElementTree(root).write(
    Path(__file__).with_name("benchmark.jmx"),
    encoding="UTF-8", xml_declaration=True
)
print("JMX generated")
