using UnityEngine;

namespace Samurai
{
    public class Poof : MonoBehaviour
    {
        Sprite[] frames; SpriteRenderer sr; float t;

        public static void Spawn(Vector3 pos)
        {
            var go = new GameObject("Poof");
            go.transform.position = pos + Vector3.up * 0.3f;
            var sr = SamuraiAssets.NewRenderer(go, null, 29000);
            var p = go.AddComponent<Poof>();
            p.sr = sr; p.frames = SamuraiAssets.Load("Samurai/FX")["poof"];
        }

        void Update()
        {
            t += Time.deltaTime * 14f;
            int f = (int)t;
            if (f >= frames.Length) { Destroy(gameObject); return; }
            sr.sprite = frames[f];
        }
    }
}
