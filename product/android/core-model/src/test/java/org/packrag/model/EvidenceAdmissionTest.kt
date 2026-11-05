package org.packrag.model

import java.io.File
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class EvidenceAdmissionTest {
    private fun contract()=JSONObject(File(System.getProperty("packrag.repo"),"product/tests/fixtures/admission-v2-contracts.json").readText())
    @Test fun sharedCandidateWiseGateVectors() {
        val cases=contract().getJSONArray("gates")
        for(i in 0 until cases.length()) {
            val c=cases.getJSONObject(i);val rows=c.getJSONArray("signals")
            val signals=(0 until rows.length()).map { j->val r=rows.getJSONArray(j)
                RelevanceSignal(r.getBoolean(0),if(r.isNull(1))null else r.getInt(1),if(r.isNull(2))null else r.getInt(2),r.getDouble(3),r.getBoolean(4),
                    if(r.isNull(5))null else r.getDouble(5),if(r.isNull(6))null else r.getDouble(6)) }
            val expected=c.getJSONArray("expected")
            assertEquals(c.getString("id"),(0 until expected.length()).map { expected.getBoolean(it) },RelevanceGate.markAll(signals))
        }
    }
    @Test fun sharedDeclaredCompanionClosureVectors() {
        val cases=contract().getJSONArray("scopes")
        for(i in 0 until cases.length()) {
            val c=cases.getJSONObject(i);val rows=c.getJSONArray("items")
            val items=(0 until rows.length()).map { j->val r=rows.getJSONArray(j);val pair=r.getJSONArray(1);val required=r.getJSONArray(3)
                AdmissionItem(r.getString(0),pair.getString(0) to pair.getString(1),r.getBoolean(2),
                    (0 until required.length()).map { n->required.getJSONArray(n).let { it.getString(0) to it.getString(1) } }) }
            if(c.has("error")) assertEquals(c.getString("error"),assertThrows(AdmissionScopeFailure::class.java) { EvidenceAdmission.focusedKeys(items) }.state)
            else { val e=c.getJSONArray("expected");assertEquals(c.getString("id"),(0 until e.length()).map { e.getString(it) },EvidenceAdmission.focusedKeys(items)) }
        }
    }
}
