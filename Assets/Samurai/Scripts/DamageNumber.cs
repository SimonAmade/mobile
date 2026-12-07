using UnityEngine;

namespace Samurai
{
    /// <summary>Chiffres de dégâts en pixel art qui sautent et disparaissent.</summary>
    public class DamageNumber : MonoBehaviour
    {
        float t; Vector3 start; SpriteRenderer[] parts;

        public static void Spawn(Vector3 pos, int value, bool crit, bool onPlayer)
        {
            var go = new GameObject("Damage " + value);
            go.transform.position = pos;
            string set = crit ? "digit_y_" : "digit_w_";
            string txt = value.ToString();
            float w = 0.5f; // 8 px par chiffre
            for (int i = 0; i < txt.Length; i++)
            {
                var c = new GameObject(txt[i].ToString());
                c.transform.SetParent(go.transform, false);
                c.transform.localPosition = new Vector3((i - (txt.Length - 1) / 2f) * w, 0, 0);
                var sr = SamuraiAssets.NewRenderer(c, SamuraiAssets.Single("Samurai/FX/" + set + txt[i]), 30000);
                if (onPlayer) sr.color = new Color(1f, 0.55f, 0.55f);
            }
            if (crit) go.transform.localScale = Vector3.one * 1.3f;
            go.AddComponent<DamageNumber>();
        }

        void Start() { start = transform.position; parts = GetComponentsInChildren<SpriteRenderer>(); }

        void Update()
        {
            t += Time.deltaTime;
            // petit saut puis montée lente
            float y = t < 0.15f ? t / 0.15f * 0.5f : 0.5f + (t - 0.15f) * 0.6f;
            transform.position = start + Vector3.up * Mathf.Round(y * 16) / 16f;
            if (t > 0.6f) foreach (var p in parts) { var c = p.color; c.a = Mathf.Clamp01(1 - (t - 0.6f) / 0.3f); p.color = c; }
            if (t > 0.9f) Destroy(gameObject);
        }
    }
}
